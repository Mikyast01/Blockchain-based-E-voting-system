from django.db import models
from organization.models import Organization


class Election(models.Model):
    ELECTION_TYPES = [
        ('NATIONAL', 'National'),
        ('ORGANIZATION', 'Organization'),

    ]
    title = models.CharField(max_length=255)
    description = models.TextField()
    election_type = models.CharField(max_length=20, choices=ELECTION_TYPES)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    contract_address = models.CharField(max_length=255, null=True, blank=True)

class candidate(models.Model):
    name = models.CharField(max_length=255)
    election = models.ForeignKey(Election, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to='candidates/photos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)