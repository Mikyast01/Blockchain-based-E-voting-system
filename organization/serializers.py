from rest_framework import serializers
from .models import Organization, OrganizationMember, department,User

from django.db import transaction
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
import logging
from .models import OrganizationMember, Token

logger = logging.getLogger(__name__)


@transaction.atomic
def invite_employee_to_department(invited_by, invitee, organization_id, department):
    # Prevent duplicate memberships
    if OrganizationMember.objects.filter(
        user=invitee,
        organization_id=organization_id,
        department=department,
        is_active=True
    ).exists():
        raise ValidationError("User is already a member of this department.")

    # Create membership
    member = OrganizationMember.objects.create(
        user=invitee,
        organization_id=organization_id,
        department=department,
        role='EMPLOYEE',
        is_active=True,
        is_verified=False,
    )

    # Generate join token
    token = Token.objects.create(
        created_by=invited_by,
        organization_id=organization_id,
        role='EMPLOYEE',
        department=department,
        invited_email=invitee.email,
    )

    # Send email
    try:
        send_mail(
            subject="You're invited to join a department",
            message=f"Click to join: https://127.com/join/{token.token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[invitee.email],
        )
    except Exception as e:
        logger.error(f"Failed to send join email to {invitee.email}: {e}")

    return member, token


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = '__all__'
class OrganizationMemberSerializer(serializers.ModelSerializer):
    user = serializers.SlugRelatedField(
        queryset=User.objects.all(),
        slug_field='username'
    )
    join_token = serializers.CharField(read_only=True)

    class Meta:
        model = OrganizationMember
        fields = ['user', 'department', 'join_token']
class departmentSerializer(serializers.ModelSerializer):
    department_head = serializers.SlugRelatedField(
        queryset=User.objects.all(),
        slug_field='username'  # Allows submitting department_head by username
    )

    class Meta:
        model = department
        fields = ['name', 'department_head']


class createdepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = department
        fields = ['name', 'organization', 'department_head', 'created_by']

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['created_by'] = user
        return super().create(validated_data)