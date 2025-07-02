from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from django.core.mail import send_mail
from django.conf import settings
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.views import APIView
from .models import Organization, department, OrganizationMember, Token
from .serializers import OrganizationSerializer, OrganizationMemberSerializer, departmentSerializer,createdepartmentSerializer
from django.db import transaction
import logging
from django.db.models import Q


# Permissions
class IsManager(BasePermission):
    def has_permission(self, request, view):
        return OrganizationMember.objects.filter(
            user=request.user,
            role='MANAGER',
            is_active=True
        ).exists()

# Create organization
class createOrganization(generics.CreateAPIView):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        organization = serializer.save(created_by=self.request.user)
        # Create membership for creator
        OrganizationMember.objects.create(
            user=self.request.user,
            organization=organization,
            role='MANAGER',  # or 'OWNER' if you define it
            is_active=True,
            is_verified=True
        )

    def get_object(self):
        obj = super().get_object()
        if obj.created_by != self.request.user:
            raise PermissionDenied("You are not allowed to access this organization.")
        return obj

# Create department
from django.contrib.auth import get_user_model
class createDepartment(generics.CreateAPIView):
    queryset = department.objects.all()
    serializer_class = createdepartmentSerializer
    permission_classes = [IsAuthenticated]
    user = get_user_model()   

    def create(self, request, *args, **kwargs):
        user = request.user
        org_id = request.data.get("organization_id")
        print ("this is : ",org_id)
        print("Checking membership for user ID:", user.id)
        print("Checking for org ID:", org_id)
        if not org_id:
            raise PermissionDenied("Organization ID is required.")

        try:
            member = OrganizationMember.objects.filter(
                user=user,
                organization_id=org_id,
                is_active=True
            ).first()

            if not member:
                raise PermissionDenied("You are not part of this active organization.")

        except Exception as e:
             raise PermissionDenied(f"Unexpected error occurred: {str(e)}")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(organization=member.organization, created_by=user)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

# Create department head
class createDepartmentHead(generics.CreateAPIView):
    serializer_class = OrganizationMemberSerializer
    permission_classes = [IsAuthenticated, IsManager]

    def post(self, request, *args, **kwargs):
        user = request.user
        org_id = request.data.get("organization_id")
        email = request.data.get("email")
        department = request.data.get("department")

        if not org_id or not email or not department:
            raise ValidationError("organization_id, email, and department are required.")

        try:
            member = OrganizationMember.objects.get(
                user=user,
                organization_id=org_id,
                is_active=True,
                role='MANAGER'
            )
            
        except OrganizationMember.DoesNotExist:
            raise PermissionDenied("You're not a manager in this organization.")
        except OrganizationMember.MultipleObjectsReturned:
            raise PermissionDenied("Multiple memberships found. Contact admin.")

        # Prevent duplicate department head
        if OrganizationMember.objects.filter(
            user__email=email,
            organization_id=org_id,
            department=department,
            is_active=True
        ).exists():
            raise ValidationError("This user is already a member of this department.")

        try:
            invitee_user = get_user_model().objects.get(email=email)
        except get_user_model().DoesNotExist:
            raise ValidationError("User with this email does not exist.")

        with transaction.atomic():
            new_member = OrganizationMember.objects.create(
                user=invitee_user,
                organization=member.organization,
                department=department,
                role='DEPARTMENT_HEAD',
                is_active=True,
                is_verified=False
            )

            join_token = Token.objects.create(
                created_by=user,
                organization=member.organization,
                role='DEPARTMENT_HEAD',
                department=department,
                
            )

            try:
                send_mail(
                    subject="You're invited to join as a Department Head",
                    message=f"Click here to join: http://127.0.0.1:8000/api/organization/join/{join_token.token}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                )
                
            except Exception as e:
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to send email to {email}: {e}")

        serializer = self.get_serializer(instance=new_member)
        response_data = serializer.data
        response_data["join_token"] = join_token.token

        return Response(response_data, status=status.HTTP_201_CREATED)






class createEmployee(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrganizationMemberSerializer
    permission_classes = [IsAuthenticated, IsManager]

    def post(self, request, *args, **kwargs):
        user = request.user
        org_id = request.data.get("organization_id")
        email = request.data.get("email")
        department = request.data.get("department")

        if not org_id or not email or not department:
            raise ValidationError("organization_id, email, and department are required.")

        try:
            member = OrganizationMember.objects.get(
                user=user,
                organization_id=org_id,
                is_active=True,
                role__in=['MANAGER','DEPARTMENT_HEAD']
            )
            
        except OrganizationMember.DoesNotExist:
            raise PermissionDenied("You're not a manager in this organization.")
        except OrganizationMember.MultipleObjectsReturned:
            raise PermissionDenied("Multiple memberships found. Contact admin.")

        # Prevent duplicate department head
        # if OrganizationMember.objects.filter(
        #     user__email=email,
        #     organization_id=org_id,
        #     department=department,
        #     is_active=True
        # ).exists():
        #     raise ValidationError("This user is already a member of this department.")

        try:
            invitee_user = get_user_model().objects.get(email=email)
        except get_user_model().DoesNotExist:
            raise ValidationError("User with this email does not exist.")

        with transaction.atomic():
            new_member = OrganizationMember.objects.create(
                user=invitee_user,
                organization=member.organization,
                department=department,
                role='EMPLOYEE',
                is_active=True,
                is_verified=False
            )

            join_token = Token.objects.create(
                created_by=user,
                organization=member.organization,
                role='EMPLOYEE',
                department=department,
                
            )

            try:
                send_mail(
                    subject="You're invited to join as a Employee",
                    message=f"Click here to join: http://127.0.0.1:8000/api/organization/join/{join_token.token}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                )
            except Exception as e:
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to send email to {email}: {e}")

        serializer = self.get_serializer(instance=new_member)
        response_data = serializer.data
        response_data["join_token"] = join_token.token

        return Response(response_data, status=status.HTTP_201_CREATED)


# Create employee


from rest_framework.exceptions import PermissionDenied, ValidationError

class JoinOrganizationWithToken(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, token):
        user = request.user

        try:
            join_token = Token.objects.get(token=token)
        except Token.DoesNotExist:
            raise ValidationError("Invalid or expired token.")

        # if join_token.invited_email and join_token.invited_email != user.email:
        #     raise PermissionDenied("This token is not for your email.")

        # Check if user is already a member
        exists = OrganizationMember.objects.filter(
            user=user,
            organization=join_token.organization,
            is_active=True
        ).exists()

        if exists:
            return Response({"detail": "You are already a member of this organization."})

        # Create membership
        OrganizationMember.objects.create(
            user=user,
            organization=join_token.organization,
            role=join_token.role,
            department=join_token.department,
            is_active=True,
            is_verified=True
        )

        # Mark token used or delete
        join_token.delete()

        return Response({"detail": "You have joined the organization successfully."})
