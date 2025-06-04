# # utils/ocr_utils.py

# import pytesseract
# from PIL import Image
# import re
# from datetime import datetime

# def extract_verification_data(image_path):
#     text = pytesseract.image_to_string(Image.open(image_path))
#     result = {
#         "ocr_raw_text": text,
#     }

#     # Full Name
#     name_match = re.search(r"Surname\s+.*?\n([A-Za-z ]+)", text)
#     if name_match:
#         result['full_name'] = name_match.group(1).strip()

#     # FCN
#     fcn_match = re.search(r'FCN\s+(\d{6,})', text)
#     if fcn_match:
#         result['id_number'] = fcn_match.group(1)

#     # DOB (Gregorian)
#     dob_match = re.search(r'Date of Birth\s+.*?\n(?:\d{2}/\S{3}/\d{4})\s+(\d{2}/\S{3}/\d{4})', text)
#     if dob_match:
#         try:
#             result['dob'] = datetime.strptime(dob_match.group(1), "%d/%b/%Y").date()
#         except:
#             pass

#     # Gender
#     gender_match = re.search(r'SEX\s+.*?\n([A-Za-z]+)', text)
#     if gender_match:
#         g = gender_match.group(1).lower()
#         result['gender'] = 'M' if g == 'Male' else 'F' if g == 'Female' else 'O'

#     # Nationality
#     nationality_match = re.search(r'Country of Citizenship.*?\n([A-Z]{2})', text)
#     if nationality_match:
#         result['nationality'] = nationality_match.group(1)

#     return result
