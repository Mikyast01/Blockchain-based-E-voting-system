from django.db import models
from accounts.models import User
import uuid


class Organization(models.Model):
    name = models.CharField(max_length=255)
    registration_number = models.CharField(max_length=50, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.registration_number:
            self.registration_number = f'{self.name}-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)
    address = models.TextField()
    phone_number = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True)
    website = models.URLField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='organizations', editable=False)
    is_active = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)

class department(models.Model):
    name = models.CharField(max_length=100)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='departments')
    department_head = models.ForeignKey(User, on_delete=models.CASCADE, related_name='department_heads', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='departments', editable=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
class OrganizationMember(models.Model):
    ROLES = [
        ('EMPLOYEE', 'Employee'),
        ('MANAGER', 'Manager'),
        ('DEPARTMENT_HEAD', 'Department Head')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='members')
    role = models.CharField(max_length=20, choices=ROLES)
    token = models.CharField(max_length=255, unique=True, default=uuid.uuid4)
    department = models.CharField(max_length=100, null=True, blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.role} token for {self.organization.name}"
    
class Token(models.Model):
    ROLES = [
        ('DEPARTMENT_HEAD', 'Department Head'),
        ('EMPLOYEE', 'Employee'),
    ]

    token = models.CharField(max_length=100, unique=True, default=uuid.uuid4)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='issued_tokens')
    organization = models.ForeignKey('Organization', on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLES)
    department = models.CharField(max_length=100, null=True, blank=True)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.role} token for {self.organization.name}"