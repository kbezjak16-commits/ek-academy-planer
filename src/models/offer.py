from flask_sqlalchemy import SQLAlchemy
from src.models.user import db

class Offer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(100), nullable=True)  # e.g., "Bewegte Pause", "Lernband", "Schul-AG"
    required_materials = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self):
        return f'<Offer {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'required_materials': self.required_materials,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
