from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    USER_TYPES = [
        ('VOTER', 'Voter'),
        ('OFFICIAL', 'Official'),
        ('OBSERVER', 'Observer'),
        ('AGENT', 'Agent'),
        ('ADMIN', 'Admin'),
    ]

    user_type = models.CharField(max_length=10, choices=USER_TYPES, default='VOTER')
    fayda_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    phone_number = models.CharField(max_length=15, unique=True, null=True, blank=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    wallet_address = models.CharField(max_length=42,  null=True, blank=True)
    is_baned = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} ({self.user_type})"
