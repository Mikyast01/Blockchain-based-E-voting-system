import pytesseract
from PIL import Image
import cv2
from pyzbar.pyzbar import decode
from deepface import DeepFace
import re

def extract_text(image_path):
    img = Image.open(image_path)
    return pytesseract.image_to_string(img)

def decode_qr(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    qr_data = decode(gray)
    for obj in qr_data:
        return obj.data.decode('utf-8')
    return ""

def match_faces(img1_path, img2_path):
    try:
        result = DeepFace.verify(img1_path, img2_path)
        return result['verified']
    except:
        return False

def extract_phone(qr_string):
    match = re.search(r'\+251[0-9 ]{8,}', qr_string)
    return match.group(0) if match else ''

def extract_address(qr_string):
    for city in ['Addis Ababa', 'Adama', 'Bahir Dar', 'Dire Dawa', 'Gondar']:
        if city in qr_string:
            return city
    return 'Unknown'

def parse_ocr_fields(text):
    data = {
        "full_name": "",
        "sex": "",
        "birth_date": "",
        "id_number": "",
        "issue_date": "",
        "expiry_date": ""
    }

    # English & Amharic keywords
    lines = text.split('\n')
    for line in lines:
        if 'Name' in line or 'ስም' in line:
            data["full_name"] = line.split(':')[-1].strip()
        elif 'Sex' in line or 'ፆታ' in line:
            data["sex"] = line.split(':')[-1].strip()
        elif 'Date of Birth' in line or 'ቀን' in line:
            data["birth_date"] = line.split(':')[-1].strip()
        elif 'ID' in line:
            data["id_number"] = line.split(':')[-1].strip()
        elif 'Issue' in line or 'የተሰጠበት' in line:
            data["issue_date"] = line.split(':')[-1].strip()
        elif 'Expiry' in line or 'የሚያበቃበት' in line:
            data["expiry_date"] = line.split(':')[-1].strip()

    return data
