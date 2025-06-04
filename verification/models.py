# models.py
from django.db import models
from accounts.models import User
from django.core.validators import RegexValidator

class Verification(models.Model):
    VERIFICATION_STATUS = [
        ('PENDING', 'Pending'),
        ('UNDER_REVIEW', 'Under Review'),
        ('VERIFIED', 'Verified'),
        ('REJECTED', 'Rejected'),
    ]
    
    ID_TYPES = [
        ('DIGITAL_ID', 'Ethiopian Digital ID'),
        ('PASSPORT', 'Passport'),
        ('DRIVING_LICENSE', "Driver's License"),
        ('OTHER', 'Other'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='verification')
    
    # ID Information
    id_type = models.CharField(max_length=20, choices=ID_TYPES, default='DIGITAL_ID')
    id_number = models.CharField(
        max_length=50,
        blank=True,
        validators=[RegexValidator(
            regex=r'^[A-Z0-9\-]+$',
            message='ID number must contain only letters, numbers, and hyphens'
        )]
    )
    id_issue_date = models.DateField(null=True, blank=True)
    id_expiry_date = models.DateField(null=True, blank=True)
    
    # Personal Information
    full_name = models.CharField(max_length=255, blank=True)
    full_name_amharic = models.CharField(max_length=255, blank=True)
    dob = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, blank=True, choices=[('M', 'Male'), ('F', 'Female')])
    nationality = models.CharField(max_length=100, default='Ethiopian')
    
    # Contact Information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+251911223344'"
    )
    phone_number = models.CharField(max_length=15, blank=True, validators=[phone_regex])
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    # Document Uploads
    id_front = models.ImageField(upload_to='verification/id_front/')
    id_back = models.ImageField(upload_to='verification/id_back/', null=True, blank=True)
    selfie = models.ImageField(upload_to='verification/selfie/')
    proof_of_address = models.FileField(upload_to='verification/poa/', null=True, blank=True)
    
    # Verification Data
    ocr_raw_text = models.TextField(blank=True)
    face_match_score = models.FloatField(null=True, blank=True)
    is_face_match = models.BooleanField(default=False)
    document_verified = models.BooleanField(default=False)
    
    # Status Information
    status = models.CharField(max_length=12, choices=VERIFICATION_STATUS, default='PENDING')
    rejection_reason = models.TextField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_verifications')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_status_display()}"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'KYC Verification'
        verbose_name_plural = 'KYC Verifications'