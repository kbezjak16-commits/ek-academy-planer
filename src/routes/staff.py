from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from src.models.staff import Staff
from src.models.user import db

staff_bp = Blueprint('staff', __name__)

@staff_bp.route('/staff', methods=['GET'])
@login_required
def get_staff():
    """Get all staff members"""
    if current_user.is_admin:
        # Admin can see all staff
        staff_members = Staff.query.all()
    else:
        # Regular users can only see themselves
        staff_members = [current_user]
    
    return jsonify([staff.to_dict() for staff in staff_members])

@staff_bp.route('/staff', methods=['POST'])
@login_required
def create_staff():
    """Create a new staff member (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    if not data or not data.get('name') or not data.get('email'):
        return jsonify({'error': 'Name and email are required'}), 400
    
    # Check if email already exists
    existing_staff = Staff.query.filter_by(email=data.get('email')).first()
    if existing_staff:
        return jsonify({'error': 'Staff member with this email already exists'}), 409
    
    staff = Staff(
        name=data.get('name'),
        email=data.get('email'),
        phone=data.get('phone', ''),
        skills=data.get('skills', ''),
        is_admin=data.get('is_admin', False)
    )
    
    # Set password if provided
    if data.get('password'):
        staff.set_password(data.get('password'))
    
    db.session.add(staff)
    db.session.commit()
    
    return jsonify(staff.to_dict()), 201

@staff_bp.route('/staff/<int:staff_id>', methods=['GET'])
@login_required
def get_staff_member(staff_id):
    """Get a specific staff member"""
    if not current_user.is_admin and current_user.id != staff_id:
        return jsonify({'error': 'Access denied'}), 403
    
    staff = Staff.query.get_or_404(staff_id)
    return jsonify(staff.to_dict())

@staff_bp.route('/staff/<int:staff_id>', methods=['PUT'])
@login_required
def update_staff(staff_id):
    """Update a staff member"""
    if not current_user.is_admin and current_user.id != staff_id:
        return jsonify({'error': 'Access denied'}), 403
    
    staff = Staff.query.get_or_404(staff_id)
    data = request.get_json()
    
    if data.get('name'):
        staff.name = data.get('name')
    if data.get('email'):
        # Check if email is already taken by another user
        existing_staff = Staff.query.filter_by(email=data.get('email')).first()
        if existing_staff and existing_staff.id != staff_id:
            return jsonify({'error': 'Email already taken'}), 409
        staff.email = data.get('email')
    if 'phone' in data:
        staff.phone = data.get('phone')
    if 'skills' in data:
        staff.skills = data.get('skills')
    
    # Only admin can change admin status
    if current_user.is_admin and 'is_admin' in data:
        staff.is_admin = data.get('is_admin')
    
    # Password change
    if data.get('password'):
        staff.set_password(data.get('password'))
    
    db.session.commit()
    return jsonify(staff.to_dict())

@staff_bp.route('/staff/<int:staff_id>', methods=['DELETE'])
@login_required
def delete_staff(staff_id):
    """Delete a staff member (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    if current_user.id == staff_id:
        return jsonify({'error': 'Cannot delete yourself'}), 400
    
    staff = Staff.query.get_or_404(staff_id)
    db.session.delete(staff)
    db.session.commit()
    
    return '', 204
