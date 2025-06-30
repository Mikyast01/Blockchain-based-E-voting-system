from rest_framework import serializers
from .models import KYCProfile
from django.core.validators import FileExtensionValidator

class KYCSerializer(serializers.ModelSerializer):
    id_front = serializers.ImageField(
        max_length=100,
        allow_empty_file=False,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])]
    )
    id_back = serializers.ImageField(
        max_length=100,
        allow_empty_file=True,
        required=False,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])]
    )
    selfie = serializers.ImageField(
        max_length=100,
        allow_empty_file=False,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])]
    )

    class Meta:
        model = KYCProfile
        fields = [
            'id_front', 'id_back', 'selfie',
            'full_name', 'sex', 'birth_date', 'id_number',
            'lf_number', 'tlc_number', 'expiry_date',
            'phone_number', 'nationality', 'address',
            'match_score', 'status', 'rejection_reason',
            'submitted_at', 'processed_at'
        ]
        read_only_fields = [
            'full_name', 'sex', 'birth_date', 'id_number',
            'lf_number', 'tlc_number', 'expiry_date',
            'phone_number', 'nationality', 'address',
            'match_score', 'status', 'rejection_reason',
            'submitted_at', 'processed_at'
        ]

    def validate(self, data):
        """Additional validation for KYC submission"""
        if not data.get('id_front') or not data.get('selfie'):
            raise serializers.ValidationError("Both ID front and selfie are required")
        return data