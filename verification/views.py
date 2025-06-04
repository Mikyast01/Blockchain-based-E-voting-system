from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import cv2
import base64
import numpy as np
from PIL import Image
from io import BytesIO
import pytesseract
import re
from .models import Verification    
from .serializers import VerificationSerializer
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class PreprocessImageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        file = request.FILES.get("image")
        filter_type = request.data.get("filter", "binary")  # Default to 'binary'

        if not file:
            return Response({"error": "No image uploaded."}, status=400)

        if not file.content_type.startswith('image/'):
            return Response({"error": "Uploaded file is not an image."}, status=400)

        if file.size > 5 * 1024 * 1024:  # 5MB limit
            return Response({"error": "Image size exceeds 5MB limit."}, status=400)

        try:
            pil_image = Image.open(file).convert("RGB")
            cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

            # Process filters
            if filter_type == "grayscale":
                gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
                processed = gray

            elif filter_type == "binary":
                gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
                _, processed = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

            elif filter_type == "blur":
                processed = cv2.GaussianBlur(cv_image, (15, 15), 0)

            elif filter_type == "edge":
                gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
                processed = cv2.Canny(gray, 100, 200)

            elif filter_type == "invert":
                processed = cv2.bitwise_not(cv_image)

            else:
                return Response({"error": f"Filter '{filter_type}' not supported."}, status=400)

            # Convert processed image back to PIL Image for encoding
            if len(processed.shape) == 2:  # single channel (grayscale)
                pil_processed = Image.fromarray(processed)
            else:
                pil_processed = Image.fromarray(cv2.cvtColor(processed, cv2.COLOR_BGR2RGB))

            buffer = BytesIO()
            pil_processed.save(buffer, format="JPEG")
            buffer.seek(0)

            base64_image = base64.b64encode(buffer.getvalue()).decode("utf-8")

            return Response({
                "message": f"Image processed successfully with filter '{filter_type}'.",
                "preprocessed_image_base64": f"data:image/jpeg;base64,{base64_image}",
                "width": pil_processed.width,
                "height": pil_processed.height
            })
        except Exception as e:
            logger.error(f"Image processing failed: {str(e)}", exc_info=True)
            return Response({"error": f"Image processing failed: {str(e)}"}, status=500)


class IDUploadOCRView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        file = request.FILES.get("id_front")
        if not file:
            return Response({"error": "No ID front image uploaded."}, status=400)

        def parse_date(date_str):
            try:
                return datetime.strptime(date_str, "%Y/%b/%d").date()
            except ValueError:
                return None

        try:
            pil_image = Image.open(file).convert("RGB")
            cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            pil_thresh = Image.fromarray(thresh)

            text = pytesseract.image_to_string(pil_thresh)
            logger.info(f"OCR extracted text: {text}")

        except Exception as e:
            logger.error(f"OCR failed: {str(e)}", exc_info=True)
            return Response({"error": f"OCR failed: {str(e)}"}, status=500)

        extracted = {"ocr_raw_text": text}

        # Full Name (simple flexible pattern: 2 or 3 capitalized words)
        name_match = re.search(r'\b([A-Z][a-z\'-]+(?:\s[A-Z][a-z\'-]+){1,2})\b', text)
        if name_match:
            extracted['full_name'] = name_match.group(1).strip()

        # ID Number - 16 digits in groups of 4 separated by spaces
        fan_match = re.search(r'(\d{4}\s\d{4}\s\d{4}\s\d{4})', text)
        if fan_match:
            extracted['id_number'] = fan_match.group(1).replace(" ", "")
        else:
            extracted['id_number'] = 'None'

        # DOB
        dob_match = re.search(r'Date\s+of\s+Birth\s*[:\-]?\s*(?:\n\s*)?(\d{4}/[A-Za-z]{3}/\d{2})', text, re.IGNORECASE)
        if not dob_match:
            dob_match = re.search(r'\d{4}/[A-Za-z]{3}/\d{2}', text)
        if dob_match:
            dob_str = dob_match.group(1) if dob_match.lastindex else dob_match.group(0)
            extracted['dob'] = parse_date(dob_str)
        else:
            extracted['dob'] = None

        # ID Expiry
        id_expiry_match = re.search(r'Date\s+of\s+Expiry\s*[:\-]?\s*(?:\n\s*)?(\d{4}/[A-Za-z]{3}/\d{2})', text, re.IGNORECASE)
        if not id_expiry_match:
            fallback_dates = re.findall(r'\d{4}/[A-Za-z]{3}/\d{2}', text)
            id_expiry_str = fallback_dates[1] if len(fallback_dates) >= 2 else None
        else:
            id_expiry_str = id_expiry_match.group(1)

        extracted['id_expiry'] = parse_date(id_expiry_str) if id_expiry_str else None

        # ID Issued
        id_issued_match = re.search(r'Date\s+of\s+Issue\s*[:\-]?\s*(?:\n\s*)?(\d{4}/[A-Za-z]{3}/\d{2})', text, re.IGNORECASE)
        if not id_issued_match:
            fallback_dates = re.findall(r'\d{4}/[A-Za-z]{3}/\d{2}', text)
            id_issued_str = fallback_dates[1] if len(fallback_dates) >= 2 else None
        else:
            id_issued_str = id_issued_match.group(1)

        extracted['id_issued'] = parse_date(id_issued_str) if id_issued_str else None

        # Gender Extraction
        g = None
        gender_match = re.search(r'\bSEX\b[:\s\-]*([A-Za-z]+)', text, re.IGNORECASE)
        if gender_match and gender_match.lastindex:
            g = gender_match.group(1).strip().lower()
        else:
            fallback_match = re.search(r'\b(Male|Female)\b', text, re.IGNORECASE)
            if fallback_match:
                g = fallback_match.group(1).strip().lower()

        if g:
            if 'male' in g:
                extracted['gender'] = 'M'
            elif 'female' in g:
                extracted['gender'] = 'F'
            else:
                extracted['gender'] = 'O'
        else:
            extracted['gender'] = 'O'  # Unknown or OCR failure

        # Nationality
        nationality_match = re.search(r'Country of Citizenship\s*[:\-]?\s*([A-Z]{2,})', text, re.IGNORECASE)
        if nationality_match and nationality_match.lastindex:
            extracted['nationality'] = nationality_match.group(1)
        else:
            extracted['nationality'] = 'Ethiopian'

        # Address and City (using same capture for simplicity)
        address_match = re.search(r'(Address|Region|City)[\s:]+([^\n]+)', text, re.IGNORECASE)
        extracted['address'] = address_match.group(2).strip() if address_match else ''
        extracted['city'] = address_match.group(2).strip() if address_match else ''

        # Save to DB
        verification, _ = Verification.objects.get_or_create(user=request.user)
        verification.ocr_raw_text = extracted.get("ocr_raw_text", "")
        verification.full_name = extracted.get("full_name", "")
        verification.id_number = extracted.get("id_number", "")
        verification.dob = extracted.get("dob", None)
        verification.id_expiry_date = extracted.get("id_expiry", None)
        verification.id_issued_date = extracted.get("id_issued", None)
        verification.gender = extracted.get("gender", "")
        verification.nationality = extracted.get("nationality", "Ethiopian")
        verification.address = extracted.get("address", "")
        verification.city = extracted.get("city", "")

        verification.id_front = file
        # If you have an 'id_back' upload, handle separately, don't assign front file twice
        # verification.id_back = request.FILES.get("id_back", None)

        verification.save()

        return Response(VerificationSerializer(verification).data)
