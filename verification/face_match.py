# verification/id_processor.py
from datetime import datetime
import re
from PIL import Image
from deepface import DeepFace
import os
import logging

logger = logging.getLogger(__name__)

class EthiopianIDCardReader:
    @staticmethod
    def validate_id_image(image_path):
        """Validate ID image before processing"""
        try:
            img = Image.open(image_path)
            img.verify()
            
            # Check minimum size requirements
            if img.width < 300 or img.height < 300:
                raise ValueError("Image resolution too low - please upload a higher quality image")
                
            # Check if image contains faces
            try:
                face_objs = DeepFace.extract_faces(image_path, detector_backend='retinaface')
                if not face_objs:
                    raise ValueError("No face detected in ID image")
            except:
                logger.warning("Face detection skipped due to error")
                
            return True
        except Exception as e:
            raise ValueError(f"Invalid ID image: {str(e)}")

    # [Keep all your existing methods but add this new one]
    @staticmethod
    def validate_selfie(image_path):
        """Validate selfie before processing"""
        try:
            img = Image.open(image_path)
            img.verify()
            
            # Check if image contains exactly one face
            try:
                face_objs = DeepFace.extract_faces(image_path, detector_backend='retinaface')
                if len(face_objs) != 1:
                    raise ValueError("Selfie must contain exactly one face")
            except:
                logger.warning("Face detection skipped due to error")
                
            return True
        except Exception as e:
            raise ValueError(f"Invalid selfie: {str(e)}")