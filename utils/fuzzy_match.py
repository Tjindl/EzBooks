from fuzzywuzzy import fuzz

def fuzzy_match_vendor(vendor_name, vendor_list, threshold=80):
    """
    Find best matching vendor from list using fuzzy string matching
    
    Args:
        vendor_name: Name to match
        vendor_list: List of vendor objects with 'name' attribute
        threshold: Minimum match score (0-100)
    
    Returns:
        Best matching vendor object or None
    """
    if not vendor_name or not vendor_list:
        return None
    
    best_match = None
    best_score = 0
    
    for vendor in vendor_list:
        # Try both partial and full ratio
        partial_score = fuzz.partial_ratio(vendor_name.lower(), vendor.name.lower())
        full_score = fuzz.ratio(vendor_name.lower(), vendor.name.lower())
        score = max(partial_score, full_score)
        
        if score > best_score and score >= threshold:
            best_score = score
            best_match = vendor
    
    return best_match

def extract_vendor_from_text(text):
    """
    Extract potential vendor name from OCR text
    Usually the first few lines contain the vendor name
    """
    if not text:
        return None
    
    lines = text.strip().split('\n')
    # Take first non-empty line as potential vendor
    for line in lines[:5]:  # Check first 5 lines
        line = line.strip()
        if len(line) > 2:  # Ignore very short lines
            return line
    
    return None
