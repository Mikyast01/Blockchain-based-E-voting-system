from rest_framework import serializers
from .models import Organization, OrganizationMember, department,User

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


