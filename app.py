from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

from config import Config
from models import Base, Category, Card, Job, Vendor, Receipt
from services.ocr_service import OCRService
from services.categorization_service import CategorizationService
from services.export_service import ExportService
from utils.validators import allowed_file, validate_amount, validate_date, save_upload_file

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize database
engine = create_engine(app.config['SQLALCHEMY_DATABASE_URI'])
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

# Initialize directories
Config.init_app(app)


# ============= MAIN ROUTE =============

@app.route('/')
def index():
    """Serve main application page"""
    return render_template('index.html')


# ============= RECEIPT ROUTES =============

@app.route('/api/receipts/upload', methods=['POST'])
def upload_receipts():
    """Batch upload and process receipts"""
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    session = Session()
    processed_receipts = []
    
    try:
        # Get all vendors, categories, and cards for auto-categorization
        vendors = session.query(Vendor).all()
        categories = session.query(Category).all()
        cards = session.query(Card).all()
        
        for file in files:
            if file and allowed_file(file.filename):
                # Save file
                filepath = save_upload_file(file, 'receipts')
                
                # Process with OCR
                ocr_data = OCRService.process_receipt(filepath)
                
                # Auto-categorize
                categorization = CategorizationService.auto_categorize(
                    ocr_data, vendors, categories, cards
                )
                
                # Create or get vendor
                vendor_id = categorization['vendor_id']
                if not vendor_id and categorization['vendor_name']:
                    # Create new vendor
                    new_vendor = Vendor(
                        name=categorization['vendor_name'],
                        is_favorite=False
                    )
                    session.add(new_vendor)
                    session.flush()
                    vendor_id = new_vendor.id
                
                # Create receipt
                receipt = Receipt(
                    vendor_id=vendor_id,
                    category_id=categorization['category_id'],
                    card_id=categorization['card_id'],
                    amount=ocr_data['amount'] or 0.0,
                    tax=ocr_data['tax'],
                    date=ocr_data['date'],
                    image_path=filepath,
                    ocr_text=ocr_data['text'],
                    status='pending'
                )
                
                session.add(receipt)
                session.flush()
                
                processed_receipts.append({
                    'id': receipt.id,
                    'vendor_name': categorization['vendor_name'],
                    'is_new_vendor': categorization['is_new_vendor'],
                    **receipt.to_dict()
                })
        
        session.commit()
        return jsonify({
            'success': True,
            'receipts': processed_receipts,
            'count': len(processed_receipts)
        }), 200
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/api/receipts', methods=['GET'])
def get_receipts():
    """Get all receipts with optional filtering"""
    session = Session()
    
    try:
        query = session.query(Receipt)
        
        # Filter by status
        status = request.args.get('status')
        if status:
            query = query.filter(Receipt.status == status)
        
        # Filter by job
        job_id = request.args.get('job_id')
        if job_id:
            query = query.filter(Receipt.job_id == job_id)
        
        # Filter by date range
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        if start_date:
            query = query.filter(Receipt.date >= validate_date(start_date))
        if end_date:
            query = query.filter(Receipt.date <= validate_date(end_date))
        
        receipts = query.order_by(Receipt.date.desc()).all()
        
        return jsonify({
            'receipts': [r.to_dict() for r in receipts],
            'count': len(receipts)
        }), 200
        
    finally:
        session.close()


@app.route('/api/receipts/<int:receipt_id>', methods=['PUT'])
def update_receipt(receipt_id):
    """Update receipt details"""
    session = Session()
    
    try:
        receipt = session.query(Receipt).get(receipt_id)
        if not receipt:
            return jsonify({'error': 'Receipt not found'}), 404
        
        data = request.json
        
        # Update fields
        if 'vendor_id' in data:
            receipt.vendor_id = data['vendor_id']
        if 'category_id' in data:
            receipt.category_id = data['category_id']
        if 'card_id' in data:
            receipt.card_id = data['card_id']
        if 'job_id' in data:
            receipt.job_id = data['job_id']
        if 'amount' in data:
            receipt.amount = validate_amount(data['amount'])
        if 'tax' in data:
            receipt.tax = validate_amount(data['tax'])
        if 'date' in data:
            receipt.date = validate_date(data['date'])
        if 'notes' in data:
            receipt.notes = data['notes']
        if 'status' in data:
            receipt.status = data['status']
        
        session.commit()
        
        return jsonify({
            'success': True,
            'receipt': receipt.to_dict()
        }), 200
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


@app.route('/api/receipts/batch-approve', methods=['POST'])
def batch_approve_receipts():
    """Approve multiple receipts at once"""
    session = Session()
    
    try:
        data = request.json
        receipt_ids = data.get('receipt_ids', [])
        
        receipts = session.query(Receipt).filter(Receipt.id.in_(receipt_ids)).all()
        
        for receipt in receipts:
            receipt.status = 'approved'
        
        session.commit()
        
        return jsonify({
            'success': True,
            'approved_count': len(receipts)
        }), 200
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


# ============= VENDOR ROUTES =============

@app.route('/api/vendors', methods=['GET'])
def get_vendors():
    """Get all vendors"""
    session = Session()
    
    try:
        vendors = session.query(Vendor).order_by(Vendor.name).all()
        return jsonify({
            'vendors': [v.to_dict() for v in vendors]
        }), 200
    finally:
        session.close()


@app.route('/api/vendors', methods=['POST'])
def create_or_update_vendor():
    """Create new vendor or update existing"""
    session = Session()
    
    try:
        data = request.json
        vendor_id = data.get('id')
        
        if vendor_id:
            # Update existing
            vendor = session.query(Vendor).get(vendor_id)
            if not vendor:
                return jsonify({'error': 'Vendor not found'}), 404
        else:
            # Create new
            vendor = Vendor(name=data['name'])
            session.add(vendor)
        
        # Update fields
        if 'is_favorite' in data:
            vendor.is_favorite = data['is_favorite']
        if 'default_category_id' in data:
            vendor.default_category_id = data['default_category_id']
        if 'default_card_id' in data:
            vendor.default_card_id = data['default_card_id']
        
        session.commit()
        
        return jsonify({
            'success': True,
            'vendor': vendor.to_dict()
        }), 200
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


# ============= CATEGORY ROUTES =============

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all categories"""
    session = Session()
    
    try:
        categories = session.query(Category).order_by(Category.name).all()
        return jsonify({
            'categories': [c.to_dict() for c in categories]
        }), 200
    finally:
        session.close()


# ============= CARD ROUTES =============

@app.route('/api/cards', methods=['GET'])
def get_cards():
    """Get all cards"""
    session = Session()
    
    try:
        cards = session.query(Card).order_by(Card.name).all()
        return jsonify({
            'cards': [c.to_dict() for c in cards]
        }), 200
    finally:
        session.close()


@app.route('/api/cards', methods=['POST'])
def create_card():
    """Create new card"""
    session = Session()
    
    try:
        data = request.json
        card = Card(
            name=data['name'],
            last_four=data.get('last_four'),
            card_type=data.get('card_type')
        )
        session.add(card)
        session.commit()
        
        return jsonify({
            'success': True,
            'card': card.to_dict()
        }), 200
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


# ============= JOB ROUTES =============

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get all jobs"""
    session = Session()
    
    try:
        jobs = session.query(Job).filter(Job.status != 'archived').order_by(Job.created_at.desc()).all()
        return jsonify({
            'jobs': [j.to_dict(include_total=True) for j in jobs]
        }), 200
    finally:
        session.close()


@app.route('/api/jobs', methods=['POST'])
def create_job():
    """Create new job"""
    session = Session()
    
    try:
        data = request.json
        job = Job(
            name=data['name'],
            description=data.get('description'),
            status='active'
        )
        session.add(job)
        session.commit()
        
        return jsonify({
            'success': True,
            'job': job.to_dict()
        }), 200
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()


# ============= EXPORT ROUTES =============

@app.route('/api/export/csv', methods=['POST'])
def export_csv():
    """Export receipts to CSV"""
    session = Session()
    
    try:
        data = request.json
        start_date = validate_date(data.get('start_date'))
        end_date = validate_date(data.get('end_date'))
        
        receipts = ExportService.get_receipts_by_date_range(session, start_date, end_date)
        filepath = ExportService.export_to_csv(receipts)
        
        return send_file(filepath, as_attachment=True, download_name=os.path.basename(filepath))
        
    finally:
        session.close()


@app.route('/api/export/pdf', methods=['POST'])
def export_pdf():
    """Export receipts to PDF"""
    session = Session()
    
    try:
        data = request.json
        start_date = validate_date(data.get('start_date'))
        end_date = validate_date(data.get('end_date'))
        
        receipts = ExportService.get_receipts_by_date_range(session, start_date, end_date)
        filepath = ExportService.export_to_pdf(receipts)
        
        return send_file(filepath, as_attachment=True, download_name=os.path.basename(filepath))
        
    finally:
        session.close()


# ============= HEALTH CHECK =============

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'EzBooks API is running'}), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
