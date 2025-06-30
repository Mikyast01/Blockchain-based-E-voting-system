from django.db import models
from accounts.models import User

class KYCProfile(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Verified', 'Verified'),
        ('Rejected', 'Rejected'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='kyc_profile')
    id_front = models.ImageField(upload_to='kyc/ids/front/')
    id_back = models.ImageField(upload_to='kyc/ids/back/', blank=True, null=True)
    selfie = models.ImageField(upload_to='kyc/selfies/')
    
    # Personal Information
    full_name = models.CharField(max_length=200, blank=True)
    sex = models.CharField(max_length=20, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    
    # Identification Numbers
    id_number = models.CharField(max_length=50, blank=True)  # FIN
    lf_number = models.CharField(max_length=50, blank=True)
    tlc_number = models.CharField(max_length=50, blank=True)
    
    # Additional Information
    expiry_date = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    
    # Verification Results
    match_score = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    rejection_reason = models.TextField(blank=True)
    
    # Timestamps
    submitted_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'KYC Profile'
        verbose_name_plural = 'KYC Profiles'

    def __str__(self):
        return f"KYC for {self.user.username} ({self.status})"