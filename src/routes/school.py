from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from src.models.school import School
from src.models.user import db

school_bp = Blueprint('school', __name__)

@school_bp.route('/schools', methods=['GET'])
@login_required
def get_schools():
    """Get all schools"""
    schools = School.query.all()
    return jsonify([school.to_dict() for school in schools])

@school_bp.route('/schools', methods=['POST'])
@login_required
def create_school():
    """Create a new school (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'School name is required'}), 400
    
    school = School(
        name=data.get('name'),
        address=data.get('address', ''),
        contact_person=data.get('contact_person', ''),
        contact_email=data.get('contact_email', ''),
        contact_phone=data.get('contact_phone', ''),
        notes=data.get('notes', '')
    )
    
    db.session.add(school)
    db.session.commit()
    
    return jsonify(school.to_dict()), 201

@school_bp.route('/schools/<int:school_id>', methods=['GET'])
@login_required
def get_school(school_id):
    """Get a specific school"""
    school = School.query.get_or_404(school_id)
    return jsonify(school.to_dict())

@school_bp.route('/schools/<int:school_id>', methods=['PUT'])
@login_required
def update_school(school_id):
    """Update a school (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    school = School.query.get_or_404(school_id)
    data = request.get_json()
    
    if data.get('name'):
        school.name = data.get('name')
    if 'address' in data:
        school.address = data.get('address')
    if 'contact_person' in data:
        school.contact_person = data.get('contact_person')
    if 'contact_email' in data:
        school.contact_email = data.get('contact_email')
    if 'contact_phone' in data:
        school.contact_phone = data.get('contact_phone')
    if 'notes' in data:
        school.notes = data.get('notes')
    
    db.session.commit()
    return jsonify(school.to_dict())

@school_bp.route('/schools/<int:school_id>', methods=['DELETE'])
@login_required
def delete_school(school_id):
    """Delete a school (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    school = School.query.get_or_404(school_id)
    db.session.delete(school)
    db.session.commit()
    
    return '', 204
