from utils.fuzzy_match import fuzzy_match_vendor, extract_vendor_from_text
from config import Config

class CategorizationService:
    """Service for auto-categorizing receipts based on vendor and keywords"""
    
    # Keyword-based category suggestions for unknown vendors
    CATEGORY_KEYWORDS = {
        'Materials': ['depot', 'hardware', 'lumber', 'building', 'supply'],
        'Fuel': ['petro', 'gas', 'fuel', 'shell', 'esso', 'chevron'],
        'Meals': ['restaurant', 'cafe', 'coffee', 'tim hortons', 'starbucks', 'food'],
        'Equipment': ['tire', 'canadian tire', 'tool', 'equipment', 'rental'],
        'Bulk Materials': ['landscape', 'nursery', 'garden', 'soil', 'mulch', 'gravel']
    }
    
    @staticmethod
    def match_vendor(ocr_text, vendor_list):
        """
        Match OCR text to existing vendor using fuzzy matching
        
        Args:
            ocr_text: Raw OCR text from receipt
            vendor_list: List of Vendor objects from database
        
        Returns:
            Matched Vendor object or None
        """
        # Extract potential vendor name from OCR text
        vendor_name = extract_vendor_from_text(ocr_text)
        if not vendor_name:
            return None
        
        # Try fuzzy matching against known vendors
        matched_vendor = fuzzy_match_vendor(
            vendor_name, 
            vendor_list, 
            threshold=Config.FUZZY_MATCH_THRESHOLD
        )
        
        return matched_vendor
    
    @staticmethod
    def suggest_category(vendor_name, category_list):
        """
        Suggest category based on vendor name keywords
        
        Args:
            vendor_name: Name of vendor
            category_list: List of Category objects from database
        
        Returns:
            Suggested Category object or None
        """
        if not vendor_name:
            return None
        
        vendor_lower = vendor_name.lower()
        
        # Check each category's keywords
        for category_name, keywords in CategorizationService.CATEGORY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in vendor_lower:
                    # Find matching category from database
                    for cat in category_list:
                        if cat.name == category_name:
                            return cat
        
        return None
    
    @staticmethod
    def match_card(card_last_four, card_list):
        """
        Match card by last 4 digits
        
        Args:
            card_last_four: Last 4 digits from OCR
            card_list: List of Card objects from database
        
        Returns:
            Matched Card object or None
        """
        if not card_last_four:
            return None
        
        for card in card_list:
            if card.last_four == card_last_four:
                return card
        
        return None
    
    @staticmethod
    def auto_categorize(ocr_data, vendor_list, category_list, card_list):
        """
        Automatically categorize receipt based on OCR data and existing records
        
        Args:
            ocr_data: Dict with 'text', 'card_last_four', etc.
            vendor_list: List of Vendor objects
            category_list: List of Category objects
            card_list: List of Card objects
        
        Returns:
            Dict with suggested vendor_id, category_id, card_id
        """
        result = {
            'vendor_id': None,
            'category_id': None,
            'card_id': None,
            'vendor_name': None,
            'is_new_vendor': False
        }
        
        # Try to match vendor
        matched_vendor = CategorizationService.match_vendor(ocr_data['text'], vendor_list)
        
        if matched_vendor:
            result['vendor_id'] = matched_vendor.id
            result['vendor_name'] = matched_vendor.name
            
            # Use vendor's default category and card
            if matched_vendor.default_category_id:
                result['category_id'] = matched_vendor.default_category_id
            if matched_vendor.default_card_id:
                result['card_id'] = matched_vendor.default_card_id
        else:
            # New vendor - extract name and suggest category
            vendor_name = extract_vendor_from_text(ocr_data['text'])
            result['vendor_name'] = vendor_name
            result['is_new_vendor'] = True
            
            # Suggest category based on keywords
            suggested_category = CategorizationService.suggest_category(vendor_name, category_list)
            if suggested_category:
                result['category_id'] = suggested_category.id
        
        # Try to match card if not already set
        if not result['card_id'] and ocr_data.get('card_last_four'):
            matched_card = CategorizationService.match_card(
                ocr_data['card_last_four'], 
                card_list
            )
            if matched_card:
                result['card_id'] = matched_card.id
        
        return result
