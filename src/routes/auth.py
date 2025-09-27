from flask import Blueprint, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from src.models.staff import Staff
from src.models.user import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login endpoint"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    
    email = data.get('email')
    password = data.get('password')
    
    # Find user by email
    user = Staff.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Log the user in
    login_user(user, remember=True)
    
    return jsonify({
        'message': 'Login successful',
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'is_admin': user.is_admin
        }
    }), 200

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """Logout endpoint"""
    logout_user()
    return jsonify({'message': 'Logout successful'}), 200

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new staff member (admin only in production)"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'error': 'Name, email and password are required'}), 400
    
    # Check if user already exists
    existing_user = Staff.query.filter_by(email=data.get('email')).first()
    if existing_user:
        return jsonify({'error': 'User with this email already exists'}), 409
    
    # Create new user
    new_user = Staff(
        name=data.get('name'),
        email=data.get('email'),
        phone=data.get('phone', ''),
        skills=data.get('skills', ''),
        is_admin=data.get('is_admin', False)
    )
    new_user.set_password(data.get('password'))
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({
        'message': 'Registration successful',
        'user': new_user.to_dict()
    }), 201

@auth_bp.route('/current-user', methods=['GET'])
@login_required
def current_user_info():
    """Get current user information"""
    return jsonify({
        'user': {
            'id': current_user.id,
            'name': current_user.name,
            'email': current_user.email,
            'is_admin': current_user.is_admin
        }
    }), 200

@auth_bp.route('/check-auth', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    if current_user.is_authenticated:
        return jsonify({
            'authenticated': True,
            'user': {
                'id': current_user.id,
                'name': current_user.name,
                'email': current_user.email,
                'is_admin': current_user.is_admin
            }
        }), 200
    else:
        return jsonify({'authenticated': False}), 200
