import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Category, Card, Vendor
from config import Config

def seed_database():
    """Seed database with initial data for Jake's common vendors"""
    
    engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Create categories
        categories_data = [
            {'name': 'Materials', 'description': 'Building materials, hardware supplies'},
            {'name': 'Fuel', 'description': 'Gas, diesel, vehicle fuel'},
            {'name': 'Meals', 'description': 'Food, coffee, crew meals'},
            {'name': 'Equipment', 'description': 'Tools, equipment, rentals'},
            {'name': 'Bulk Materials', 'description': 'Landscape supplies, soil, mulch'},
            {'name': 'General', 'description': 'General business expenses'}
        ]
        
        categories = {}
        for cat_data in categories_data:
            existing = session.query(Category).filter_by(name=cat_data['name']).first()
            if not existing:
                cat = Category(**cat_data)
                session.add(cat)
                session.flush()
                categories[cat_data['name']] = cat
            else:
                categories[cat_data['name']] = existing
        
        # Create cards
        cards_data = [
            {'name': 'Business Visa', 'last_four': '1234', 'card_type': 'Visa'},
            {'name': 'Fuel Card', 'last_four': '8854', 'card_type': 'Fleet Card'},
            {'name': 'Business Debit', 'last_four': '', 'card_type': 'Debit'}
        ]
        
        cards = {}
        for card_data in cards_data:
            existing = session.query(Card).filter_by(name=card_data['name']).first()
            if not existing:
                card = Card(**card_data)
                session.add(card)
                session.flush()
                cards[card_data['name']] = card
            else:
                cards[card_data['name']] = existing
        
        # Create favorite vendors with defaults
        vendors_data = [
            {
                'name': 'Home Depot',
                'is_favorite': True,
                'default_category': 'Materials',
                'default_card': 'Business Visa'
            },
            {
                'name': 'ABC Landscape Supply',
                'is_favorite': True,
                'default_category': 'Bulk Materials',
                'default_card': 'Business Visa'
            },
            {
                'name': 'Petro-Canada',
                'is_favorite': True,
                'default_category': 'Fuel',
                'default_card': 'Fuel Card'
            },
            {
                'name': 'Tim Hortons',
                'is_favorite': True,
                'default_category': 'Meals',
                'default_card': 'Business Visa'
            },
            {
                'name': 'Canadian Tire',
                'is_favorite': True,
                'default_category': 'Equipment',
                'default_card': 'Business Visa'
            }
        ]
        
        for vendor_data in vendors_data:
            existing = session.query(Vendor).filter_by(name=vendor_data['name']).first()
            if not existing:
                vendor = Vendor(
                    name=vendor_data['name'],
                    is_favorite=vendor_data['is_favorite'],
                    default_category_id=categories[vendor_data['default_category']].id,
                    default_card_id=cards[vendor_data['default_card']].id
                )
                session.add(vendor)
        
        session.commit()
        print("✅ Database seeded successfully!")
        print(f"   - {len(categories_data)} categories created")
        print(f"   - {len(cards_data)} cards created")
        print(f"   - {len(vendors_data)} favorite vendors created")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error seeding database: {e}")
    finally:
        session.close()

if __name__ == '__main__':
    seed_database()
