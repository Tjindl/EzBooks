from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()

class Category(Base):
    """Expense categories (Materials, Fuel, Meals, etc.)"""
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    receipts = relationship('Receipt', back_populates='category')
    vendors = relationship('Vendor', back_populates='default_category')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description
        }


class Card(Base):
    """Payment cards (Business Visa, Fuel Card, etc.)"""
    __tablename__ = 'cards'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    last_four = Column(String(4))
    card_type = Column(String(50))  # Visa, Mastercard, Debit, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    receipts = relationship('Receipt', back_populates='card')
    vendors = relationship('Vendor', back_populates='default_card')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'last_four': self.last_four,
            'card_type': self.card_type
        }


class Job(Base):
    """Projects/jobs for expense tracking"""
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(50), default='active')  # active, completed, archived
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    # Relationships
    receipts = relationship('Receipt', back_populates='job')
    
    def to_dict(self, include_total=False):
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        if include_total:
            total = sum(r.amount for r in self.receipts if r.amount)
            data['total_expenses'] = round(total, 2)
            data['receipt_count'] = len(self.receipts)
        return data


class Vendor(Base):
    """Vendors with default categorization settings"""
    __tablename__ = 'vendors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, unique=True)
    is_favorite = Column(Boolean, default=False)
    default_category_id = Column(Integer, ForeignKey('categories.id'))
    default_card_id = Column(Integer, ForeignKey('cards.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    default_category = relationship('Category', back_populates='vendors')
    default_card = relationship('Card', back_populates='vendors')
    receipts = relationship('Receipt', back_populates='vendor')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'is_favorite': self.is_favorite,
            'default_category_id': self.default_category_id,
            'default_category_name': self.default_category.name if self.default_category else None,
            'default_card_id': self.default_card_id,
            'default_card_name': self.default_card.name if self.default_card else None
        }


class Receipt(Base):
    """Receipt records with OCR data and categorization"""
    __tablename__ = 'receipts'
    
    id = Column(Integer, primary_key=True)
    vendor_id = Column(Integer, ForeignKey('vendors.id'))
    category_id = Column(Integer, ForeignKey('categories.id'))
    card_id = Column(Integer, ForeignKey('cards.id'))
    job_id = Column(Integer, ForeignKey('jobs.id'))
    
    amount = Column(Float, nullable=False)
    tax = Column(Float)
    date = Column(DateTime, nullable=False)
    
    image_path = Column(String(500))
    ocr_text = Column(Text)
    
    status = Column(String(50), default='pending')  # pending, approved, exported
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    vendor = relationship('Vendor', back_populates='receipts')
    category = relationship('Category', back_populates='receipts')
    card = relationship('Card', back_populates='receipts')
    job = relationship('Job', back_populates='receipts')
    
    def to_dict(self):
        return {
            'id': self.id,
            'vendor_id': self.vendor_id,
            'vendor_name': self.vendor.name if self.vendor else None,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'card_id': self.card_id,
            'card_name': self.card.name if self.card else None,
            'job_id': self.job_id,
            'job_name': self.job.name if self.job else None,
            'amount': self.amount,
            'tax': self.tax,
            'date': self.date.isoformat() if self.date else None,
            'image_path': self.image_path,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
