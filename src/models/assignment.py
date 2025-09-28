from flask_sqlalchemy import SQLAlchemy
from src.models.user import db
import json

class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    
    # Foreign keys
    school_id = db.Column(db.Integer, db.ForeignKey('school.id'), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    offer_id = db.Column(db.Integer, db.ForeignKey('offer.id'), nullable=False)
    
    # Assignment details
    status = db.Column(db.String(50), default='geplant')  # geplant, bestätigt, ausgefallen
    lesson_notes = db.Column(db.Text, nullable=True)  # Specific instructions for this lesson
    attached_files_json = db.Column(db.Text, nullable=True)  # JSON array of file paths
    
    # New enhanced fields
    materials = db.Column(db.Text, nullable=True)  # JSON string for uploaded materials
    checkin_data = db.Column(db.Text, nullable=True)  # JSON string for check-in/check-out data
    photos = db.Column(db.Text, nullable=True)  # JSON string for uploaded photos
    notifications = db.Column(db.Text, nullable=True)  # JSON string for notification history
    feedback = db.Column(db.Text, nullable=True)  # JSON string for feedback and ratings
    instructions = db.Column(db.Text, nullable=True)  # Additional instructions field
    
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

    # Relationships
    school = db.relationship('School', backref=db.backref('assignments', lazy=True))
    staff = db.relationship('Staff', backref=db.backref('assignments', lazy=True))
    offer = db.relationship('Offer', backref=db.backref('assignments', lazy=True))

    def __repr__(self):
        return f'<Assignment {self.date} {self.start_time}-{self.end_time}>'

    @property
    def attached_files(self):
        """Get attached files as a list"""
        if self.attached_files_json:
            try:
                return json.loads(self.attached_files_json)
            except json.JSONDecodeError:
                return []
        return []

    @attached_files.setter
    def attached_files(self, files_list):
        """Set attached files from a list"""
        if files_list:
            self.attached_files_json = json.dumps(files_list)
        else:
            self.attached_files_json = None

    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'start_time': self.start_time.strftime('%H:%M') if self.start_time else None,
            'end_time': self.end_time.strftime('%H:%M') if self.end_time else None,
            'school_id': self.school_id,
            'staff_id': self.staff_id,
            'offer_id': self.offer_id,
            'school_name': self.school.name if self.school else None,
            'staff_name': self.staff.name if self.staff else None,
            'offer_name': self.offer.name if self.offer else None,
            'status': self.status,
            'lesson_notes': self.lesson_notes,
            'instructions': self.instructions,
            'attached_files': self.attached_files,
            'materials': json.loads(self.materials) if self.materials else [],
            'checkin_data': json.loads(self.checkin_data) if self.checkin_data else [],
            'photos': json.loads(self.photos) if self.photos else [],
            'notifications': json.loads(self.notifications) if self.notifications else [],
            'feedback': json.loads(self.feedback) if self.feedback else {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
