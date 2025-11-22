import re
import pytesseract
from PIL import Image
from PyPDF2 import PdfReader
from datetime import datetime
from io import BytesIO

class OCRService:
    """Service for extracting text and data from receipt images and PDFs"""
    
    @staticmethod
    def extract_text_from_image(image_path):
        """Extract text from image using Tesseract OCR"""
        try:
            image = Image.open(image_path)
            # Convert to RGB if needed (fixes some format issues)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            text = pytesseract.image_to_string(image, config='--oem 3 --psm 6')
            print(f"[OCR] Extracted text from {image_path}:")
            print(text)
            print("[OCR] ---End of extracted text---")
            return text
        except Exception as e:
            print(f"[OCR] Error: {e}")
            # Try alternative method
            try:
                print("[OCR] Trying alternative image processing...")
                image = Image.open(image_path)
                # Convert to grayscale for better OCR
                image = image.convert('L')
                text = pytesseract.image_to_string(image)
                print(f"[OCR] Alternative extraction successful")
                print(text)
                return text
            except Exception as e2:
                print(f"[OCR] Alternative method also failed: {e2}")
                return ""
    
    @staticmethod
    def extract_text_from_pdf(pdf_path):
        """Extract text from PDF"""
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"PDF Error: {e}")
            return ""
    
    @staticmethod
    def extract_amount(text):
        """Extract dollar amounts from text"""
        # Look for patterns like $12.34, 12.34, $12, etc.
        patterns = [
            r'TOTAL[:\s]*\$?\s*(\d+\.\d{2})',  # TOTAL: $12.34 or TOTAL: 65.50
            r'Total[:\s]*\$?\s*(\d+\.\d{2})',  # Total: 65.50
            r'AMOUNT[:\s]*\$?\s*(\d+\.\d{2})',  # AMOUNT: 12.34
            r'\$\s*(\d+\.\d{2})',  # $12.34
            r'(\d{2,}\.\d{2})',  # Any number with 2+ digits and 2 decimals
        ]
        
        amounts = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            amounts.extend([float(m) for m in matches])
        
        print(f"[OCR] Found amounts: {amounts}")
        # Return the largest amount found (usually the total)
        return max(amounts) if amounts else None
    
    @staticmethod
    def extract_date(text):
        """Extract date from receipt text"""
        # Common date patterns
        patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # 12/31/2023 or 12-31-23
            r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',  # 2023-12-31
            r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}',  # Dec 31, 2023
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    from dateutil import parser
                    return parser.parse(match.group(0))
                except:
                    continue
        
        # Default to today if no date found
        return datetime.now()
    
    @staticmethod
    def extract_tax(text):
        """Extract tax amount from receipt"""
        patterns = [
            r'Tax\s*\([^)]*\)[:\s]*\$?\s*(\d+\.\d{2})',  # Tax (GST): 7.01
            r'TAX[:\s]*\$?\s*(\d+\.\d{2})',
            r'GST[:\s]*\$?\s*(\d+\.\d{2})',
            r'HST[:\s]*\$?\s*(\d+\.\d{2})',
            r'PST[:\s]*\$?\s*(\d+\.\d{2})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                tax_val = float(match.group(1))
                print(f"[OCR] Found tax: {tax_val}")
                return tax_val
        
        print("[OCR] No tax found")
        return None
    
    @staticmethod
    def extract_card_info(text):
        """Extract card last 4 digits from receipt"""
        # Look for patterns like **** 1234, XXXX1234, ending in 1234
        patterns = [
            r'\*{3,4}[\sx]?\s*(\d{4})',  # **** 1234 or ***x 1234 (OCR error)
            r'X{4}\s*(\d{4})',  # XXXX 1234
            r'ending\s+in\s+(\d{4})',  # ending in 1234
            r'#\s*(\d{4})',  # #1234
            r'VISA[\s\*x]+(\d{4})',  # VISA **** 1234 or VISA ***x 1234
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                card_num = match.group(1)
                print(f"[OCR] Found card: {card_num}")
                return card_num
        
        print("[OCR] No card found")
        return None
    
    @staticmethod
    def process_receipt(file_path):
        """
        Process receipt file and extract all relevant information
        
        Returns dict with: text, amount, date, tax, card_last_four
        """
        # Determine file type and extract text
        if file_path.lower().endswith('.pdf'):
            text = OCRService.extract_text_from_pdf(file_path)
        else:
            text = OCRService.extract_text_from_image(file_path)
        
        # Extract structured data
        return {
            'text': text,
            'amount': OCRService.extract_amount(text),
            'date': OCRService.extract_date(text),
            'tax': OCRService.extract_tax(text),
            'card_last_four': OCRService.extract_card_info(text)
        }
