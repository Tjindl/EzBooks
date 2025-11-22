import os
from werkzeug.utils import secure_filename
from config import Config

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def validate_amount(amount):
    """Validate and parse amount"""
    try:
        value = float(amount)
        if value < 0:
            return None
        return round(value, 2)
    except (ValueError, TypeError):
        return None

def validate_date(date_string):
    """Validate date string"""
    from dateutil import parser
    try:
        return parser.parse(date_string)
    except (ValueError, TypeError):
        return None

def save_upload_file(file, subfolder='receipts'):
    """Save uploaded file and return path"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to avoid collisions
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        name, ext = os.path.splitext(filename)
        unique_filename = f"{name}_{timestamp}{ext}"
        
        filepath = os.path.join(Config.UPLOAD_FOLDER, subfolder, unique_filename)
        file.save(filepath)
        return filepath
    return None
