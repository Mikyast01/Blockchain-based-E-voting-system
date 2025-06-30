from rest_framework import generics
from rest_framework import request
from .models import Organization,department, OrganizationMember, Token
from .serializers import OrganizationSerializer,OrganizationMemberSerializer,departmentSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status



class IsManager(BasePermission):
    def has_permission(self, request, view):
        return OrganizationMember.objects.filter(
            user=request.user,
            role__in=[ 'MANAGER'],
            is_active=True
        ).exists()

class CreateOrganization(generics.CreateAPIView):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    def get_object(self):
        obj = super().get_object()
        if obj.created_by != self.request.user:
            raise PermissionDenied("You are not allowed to access this organization.")
        return obj
    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.save()

class CreateDepartment(generics.CreateAPIView):
    queryset = department.objects.all()
    serializer_class = departmentSerializer
    permission_classes = [IsAuthenticated]

    def create(self, serializer):
        user = self.request.user

        try:

            member = OrganizationMember.objects.get(user=user, is_active=True)
        
        except OrganizationMember.DoesNotExist:
            
            raise PermissionDenied("You are not part of any active organization.")

        serializer.save(
            organization=member.organization,
            created_by=user  
        )

class createDepartmentHead(generics.CreateAPIView):
    serializer_class = OrganizationMemberSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        user = request.user

        try:
            member = OrganizationMember.objects.get(
                user=user,
                is_active=True,
                role='MANAGER' 
            )
        except OrganizationMember.DoesNotExist:
            raise PermissionDenied("You're not a manager in any organization.")

       
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_member = serializer.save(
            organization=member.organization,
            role='DEPARTMENT_HEAD'
        )

      
        join_token = Token.objects.create(
            created_by=user,
            organization=member.organization,
            role='DEPARTMENT_HEAD',
            department=new_member.department
        )

       
        response_data = serializer.data
        response_data['join_token'] = join_token.token

        return Response(response_data, status=status.HTTP_201_CREATED)
    

class createEmployee(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrganizationMemberSerializer

    def create(self, request, *args, **kwargs):
        user = request.user

        try:
            members = OrganizationMember.objects.filter(
                user=user,
                is_active=True,
                role='DEPARTMENT_HEAD'
            )


            target_dept = request.data.get("department")

            member = members.filter(department=target_dept).first()

            if not member:
                raise PermissionDenied("You're not a department head in that department.")

        except OrganizationMember.DoesNotExist:
            raise PermissionDenied("You're not a department head in any department.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_member = serializer.save(
            organization=member.organization,
            role='EMPLOYEE'
        )

        join_token = Token.objects.create(
            created_by=user,
            organization=member.organization,
            role='EMPLOYEE',
            department=new_member.department
        )

        response_data = serializer.data
        response_data['join_token'] = join_token.token

        return Response(response_data, status=status.HTTP_201_CREATED)
