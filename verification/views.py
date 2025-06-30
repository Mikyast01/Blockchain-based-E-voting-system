# verification/views.py
from rest_framework import generics, status
from rest_framework.response import Response
from .models import KYCProfile
from .serializers import KYCSerializer
from .ocr import extract_text_from_id
from .face_match import EthiopianIDCardReader
import logging

logger = logging.getLogger(__name__)

class KYCUploadView(generics.CreateAPIView):
    queryset = KYCProfile.objects.all()
    serializer_class = KYCSerializer

    def create(self, request, *args, **kwargs):
        try:
            # Validate the uploaded files first
            if not request.FILES.get('id_front') or not request.FILES.get('selfie'):
                return Response(
                    {"error": "Both ID front image and selfie are required"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            return super().create(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"KYC upload failed: {str(e)}")
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def perform_create(self, serializer):
        kyc = serializer.save(user=self.request.user)
        
        try:
            # Process ID front
            try:
                front_text = extract_text_from_id(kyc.id_front.path)
                logger.debug(f"Extracted front text: {front_text[:200]}...")  # Log first 200 chars
            except Exception as e:
                raise ValueError(f"Front ID processing failed: {str(e)}")
            
            # Process ID back if provided
            back_text = ""
            if kyc.id_back:
                try:
                    back_text = extract_text_from_id(kyc.id_back.path)
                    logger.debug(f"Extracted back text: {back_text[:200]}...")
                except Exception as e:
                    logger.warning(f"Back ID processing failed (continuing anyway): {str(e)}")
            
            # Parse ID data
            id_processor = EthiopianIDCardReader()
            id_data = id_processor.process_id_card(front_text, back_text)
            
            # Validate required fields
            required_fields = ['full_name', 'sex', 'birth_date', 'id_number']
            for field in required_fields:
                if not id_data.get(field):
                    raise ValueError(f"Could not extract {field.replace('_', ' ')} from ID")
            
            # Update KYC profile
            kyc.full_name = id_data['full_name']
            kyc.sex = id_data['sex']
            kyc.birth_date = id_data['birth_date']
            kyc.id_number = id_data['id_number']
            
            # Add optional fields if available
            if 'phone_number' in id_data:
                kyc.phone_number = id_data['phone_number']
            if 'address' in id_data:
                kyc.address = id_data['address']
            
            # Verify faces
            try:
                verified, confidence = id_processor.verify_selfie(
                    kyc.selfie.path,
                    kyc.id_front.path
                )
                kyc.match_score = confidence
                kyc.status = "Verified" if verified else "Rejected"
                
                if not verified:
                    raise ValueError("Face verification failed - photo doesn't match ID")
                    
            except Exception as e:
                kyc.status = "Rejected"
                raise ValueError(f"Face verification failed: {str(e)}")
            
            kyc.save()
            
        except Exception as e:
            kyc.status = "Rejected"
            kyc.save()
            logger.error(f"KYC processing failed for user {self.request.user.id}: {str(e)}")
            raise  # This will be caught by the create() method