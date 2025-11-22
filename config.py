import os

class Config:
    """Application configuration"""
    
    # Base directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Database
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "ezbooks.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload settings
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    RECEIPTS_FOLDER = os.path.join(UPLOAD_FOLDER, 'receipts')
    EXPORTS_FOLDER = os.path.join(UPLOAD_FOLDER, 'exports')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'webp'}
    
    # OCR settings
    TESSERACT_CONFIG = '--oem 3 --psm 6'  # LSTM OCR Engine, assume uniform block of text
    
    # Fuzzy matching threshold
    FUZZY_MATCH_THRESHOLD = 80  # 0-100, higher = stricter matching
    
    # Secret key for sessions
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    @staticmethod
    def init_app(app):
        """Initialize application directories"""
        os.makedirs(Config.RECEIPTS_FOLDER, exist_ok=True)
        os.makedirs(Config.EXPORTS_FOLDER, exist_ok=True)
