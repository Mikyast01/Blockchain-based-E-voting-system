# verification/ocr.py
import cv2
import numpy as np
import pytesseract
from PIL import Image
import logging

logger = logging.getLogger(__name__)

def preprocess_image(image_path):
    """Enhanced image preprocessing for Ethiopian ID cards"""
    try:
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not read image file")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Apply morphological operations
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Apply sharpening
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(processed, -1, kernel)
        
        return sharpened
    except Exception as e:
        logger.error(f"Image preprocessing failed: {str(e)}")
        raise ValueError("Image preprocessing failed")

def extract_text_from_id(image_path):
    """Enhanced OCR with better error handling"""
    try:
        # Preprocess image
        processed_img = preprocess_image(image_path)
        
        # Custom configuration for ID cards
        custom_config = r'--oem 3 --ps 6 -l eng+amh'
        
        # Perform OCR
        text = pytesseract.image_to_string(
            processed_img,
            config=custom_config
        )
        
        if not text.strip():
            raise ValueError("No text could be extracted from the image")
            
        return text
    except Exception as e:
        logger.error(f"OCR processing failed: {str(e)}")
        raise ValueError("Could not process ID card image. Please ensure it's clear and properly aligned")