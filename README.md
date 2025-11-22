# 📊 EzBooks - Smart Receipt Management

A premium receipt management application designed for small business owners, featuring intelligent OCR, auto-categorization, and seamless accountant exports.

![EzBooks](https://img.shields.io/badge/Status-MVP-success)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)

## ✨ Features

### 🎯 Core Functionality
- **Batch Receipt Upload** - Upload multiple receipts at once (images & PDFs)
- **OCR Processing** - Automatic text extraction using Tesseract
- **Auto-Categorization** - Smart vendor recognition with fuzzy matching
- **Auto Card Detection** - Detects payment cards from receipt text
- **Job Tracking** - Allocate expenses to specific projects
- **Batch Approval** - Review and approve multiple receipts instantly
- **Accountant Export** - Generate CSV/PDF reports with date ranges

### 🎨 Premium Design
- **Glassmorphism UI** - Modern frosted glass effects
- **Dark Mode** - Sleek dark theme with vibrant accents
- **Smooth Animations** - Micro-interactions and transitions
- **Responsive Layout** - Works on desktop and mobile
- **Drag & Drop** - Intuitive file upload interface

### 🤖 Smart Features
- **Favorite Vendors** - Save defaults for common vendors
- **Fuzzy Matching** - Recognizes vendor names even with typos
- **Keyword Detection** - Auto-suggests categories for new vendors
- **Real-time Editing** - Update receipts inline without page refresh
- **Quick Stats** - Dashboard with pending receipts and monthly totals

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- Tesseract OCR

### 1. Install Tesseract OCR

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

### 2. Clone Repository
```bash
git clone <repository-url>
cd EzBooks
```

### 3. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
python seed_database.py
```

This will create:
- 6 expense categories (Materials, Fuel, Meals, Equipment, Bulk Materials, General)
- 3 payment cards (Business Visa, Fuel Card, Business Debit)
- 5 favorite vendors (Home Depot, ABC Landscape Supply, Petro-Canada, Tim Hortons, Canadian Tire)

### 5. Run Application
```bash
python app.py
```

The application will be available at: **http://localhost:5000**

## 📖 Usage Guide

### 1. Upload Receipts
- Click the upload zone or drag & drop receipt images/PDFs
- Supports: PNG, JPG, JPEG, PDF, WEBP
- Upload multiple files at once for batch processing

### 2. Review & Categorize
- OCR automatically extracts vendor, amount, date, tax
- Auto-categorization suggests category and card based on vendor
- Edit any field inline using dropdowns
- Tag receipts to specific jobs/projects

### 3. Batch Approval
- Review all pending receipts in the table
- Click "Approve All" to approve multiple receipts at once
- Or approve individually using the ✓ button

### 4. Export for Accountant
- Click "Export to Accountant" in sidebar
- Select date range (defaults to current month)
- Export as CSV or PDF
- CSV includes all receipt data
- PDF includes summary table and totals

### 5. Manage Vendors
- View favorite vendors in sidebar
- Click "Manage Vendors" to see all vendors
- Vendors automatically save defaults after first use

### 6. Track Jobs
- Create jobs/projects in "Manage Jobs"
- Tag receipts to jobs for expense tracking
- View total expenses per job

## 🏗️ Architecture

### Backend (Flask)
```
app.py                  # Main Flask application
models.py               # SQLAlchemy database models
config.py               # Application configuration
seed_database.py        # Database initialization

services/
  ├── ocr_service.py           # Tesseract OCR integration
  ├── categorization_service.py # Auto-categorization logic
  └── export_service.py         # CSV/PDF export

utils/
  ├── validators.py      # Input validation
  └── fuzzy_match.py     # Vendor fuzzy matching
```

### Frontend (Vanilla JS)
```
templates/
  └── index.html         # Main application template

static/
  ├── css/
  │   └── main.css       # Glassmorphism design system
  └── js/
      └── app.js         # Application logic
```

### Database Schema
- **Categories** - Expense categories
- **Cards** - Payment cards
- **Jobs** - Projects for expense allocation
- **Vendors** - Vendors with default settings
- **Receipts** - Receipt records with OCR data

## 🔧 API Endpoints

### Receipts
- `POST /api/receipts/upload` - Batch upload receipts
- `GET /api/receipts` - List receipts (with filters)
- `PUT /api/receipts/:id` - Update receipt
- `POST /api/receipts/batch-approve` - Approve multiple receipts

### Vendors
- `GET /api/vendors` - List vendors
- `POST /api/vendors` - Create/update vendor

### Categories
- `GET /api/categories` - List categories

### Cards
- `GET /api/cards` - List cards
- `POST /api/cards` - Create card

### Jobs
- `GET /api/jobs` - List jobs
- `POST /api/jobs` - Create job

### Export
- `POST /api/export/csv` - Export to CSV
- `POST /api/export/pdf` - Export to PDF

## 🎨 Design System

### Color Palette
- **Primary**: Deep blue (`hsl(220, 90%, 56%)`)
- **Secondary**: Purple (`hsl(280, 80%, 60%)`)
- **Accent**: Teal (`hsl(160, 70%, 50%)`)
- **Background**: Dark (`hsl(220, 20%, 8%)`)

### Typography
- **UI Font**: Inter
- **Monospace**: Roboto Mono

### Effects
- Glassmorphism with backdrop blur
- Smooth transitions (300ms)
- Hover animations
- Toast notifications

## 🧪 Testing

### Manual Testing
1. Upload sample receipts (images and PDFs)
2. Verify OCR extraction accuracy
3. Test auto-categorization
4. Edit receipts inline
5. Approve receipts
6. Export to CSV/PDF
7. Create jobs and tag receipts
8. Test on mobile devices

### Sample Data
The seed script creates realistic data for testing:
- Common vendors (Home Depot, Tim Hortons, etc.)
- Expense categories
- Payment cards

## 📝 User Story

**Jake the Landscaper** runs a 5-person landscaping company. He:
- Buys from the same vendors weekly
- Uses 2 cards (Business Visa, Fuel Card)
- Hates admin work and QuickBooks complexity
- Spends 2-3 hours sorting receipts every Sunday

**With EzBooks:**
- Takes photos of receipts during the week
- Uploads 18 receipts on Sunday
- Auto-categorization fills everything in
- Reviews and approves in 30 seconds
- Exports clean CSV for accountant
- **Saves 2+ hours every week**

## 🚧 Future Enhancements

- [ ] Cloud OCR integration (Google Vision, AWS Textract)
- [ ] Multi-user support with authentication
- [ ] Mobile app (React Native)
- [ ] Receipt image preview in table
- [ ] Advanced search and filtering
- [ ] Recurring expense detection
- [ ] Budget tracking and alerts
- [ ] QuickBooks integration
- [ ] Email receipt forwarding
- [ ] Mileage tracking

## 📄 License

MIT License - feel free to use for your business!

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a PR.

---

**Built with ❤️ for small business owners who hate bookkeeping**