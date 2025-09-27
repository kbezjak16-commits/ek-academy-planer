from src.models.user import db
from src.models.school import School
from src.models.staff import Staff
from src.models.offer import Offer

def init_schools():
    """Initialize the database with predefined schools"""
    schools_data = [
        {"name": "GGS Am Stadion", "address": "Köln", "notes": "Grundschule in Köln"},
        {"name": "GGS Alzeyer Straße", "address": "Köln", "notes": "Grundschule in Köln"},
        {"name": "KGS Lustheider Straße", "address": "Köln", "notes": "Katholische Grundschule in Köln"},
        {"name": "GGS Hohe Straße", "address": "Rösrath", "notes": "Grundschule in Rösrath"},
        {"name": "GGS Forsbach", "address": "Rösrath", "notes": "Grundschule in Rösrath"},
        {"name": "GGS Sülztal", "address": "Rösrath", "notes": "Grundschule in Rösrath"},
        {"name": "GGS Rösrath", "address": "Rösrath", "notes": "Grundschule in Rösrath"},
        {"name": "OGS Hoffnungsthal", "address": "Rösrath", "notes": "Offene Ganztagsschule in Rösrath"},
        {"name": "OGS Forsbach", "address": "Rösrath", "notes": "Offene Ganztagsschule in Rösrath"},
        {"name": "OGS Sülztal", "address": "Rösrath", "notes": "Offene Ganztagsschule in Rösrath"},
        {"name": "OGS Rösrath", "address": "Rösrath", "notes": "Offene Ganztagsschule in Rösrath"},
    ]
    
    for school_data in schools_data:
        # Check if school already exists
        existing_school = School.query.filter_by(name=school_data["name"]).first()
        if not existing_school:
            school = School(**school_data)
            db.session.add(school)
    
    db.session.commit()
    print(f"Initialized {len(schools_data)} schools")

def init_sample_offers():
    """Initialize the database with sample offers"""
    offers_data = [
        {"name": "Bewegte Pause", "description": "Aktive Pausengestaltung mit Sport und Bewegung", "category": "Pause"},
        {"name": "Lernband", "description": "Individuelle Lernförderung", "category": "Lernförderung"},
        {"name": "Mittagsband", "description": "Betreuung während der Mittagszeit", "category": "Betreuung"},
        {"name": "Schul-AG: Fußball", "description": "Fußball-Arbeitsgemeinschaft", "category": "Sport-AG"},
        {"name": "Schul-AG: Basketball", "description": "Basketball-Arbeitsgemeinschaft", "category": "Sport-AG"},
        {"name": "Schul-AG: Tanzen", "description": "Tanz-Arbeitsgemeinschaft", "category": "Sport-AG"},
    ]
    
    for offer_data in offers_data:
        # Check if offer already exists
        existing_offer = Offer.query.filter_by(name=offer_data["name"]).first()
        if not existing_offer:
            offer = Offer(**offer_data)
            db.session.add(offer)
    
    db.session.commit()
    print(f"Initialized {len(offers_data)} offers")

def init_admin_user():
    """Initialize an admin user"""
    admin_data = {
        "name": "Administrator",
        "email": "admin@ek-academy.de",
        "is_admin": True,
        "skills": "Verwaltung, Organisation"
    }
    
    # Check if admin already exists
    existing_admin = Staff.query.filter_by(email=admin_data["email"]).first()
    if not existing_admin:
        admin = Staff(**admin_data)
        admin.set_password("admin123")  # Default password
        db.session.add(admin)
        db.session.commit()
        print("Initialized admin user (email: admin@ek-academy.de, password: admin123)")
    else:
        print("Admin user already exists")

def initialize_all_data():
    """Initialize all sample data"""
    print("Initializing database with sample data...")
    init_schools()
    init_sample_offers()
    init_admin_user()
    print("Database initialization complete!")
