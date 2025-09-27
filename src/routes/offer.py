from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from src.models.offer import Offer
from src.models.user import db

offer_bp = Blueprint('offer', __name__)

@offer_bp.route('/offers', methods=['GET'])
@login_required
def get_offers():
    """Get all offers"""
    offers = Offer.query.all()
    return jsonify([offer.to_dict() for offer in offers])

@offer_bp.route('/offers', methods=['POST'])
@login_required
def create_offer():
    """Create a new offer (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'Offer name is required'}), 400
    
    offer = Offer(
        name=data.get('name'),
        description=data.get('description', ''),
        category=data.get('category', ''),
        required_materials=data.get('required_materials', '')
    )
    
    db.session.add(offer)
    db.session.commit()
    
    return jsonify(offer.to_dict()), 201

@offer_bp.route('/offers/<int:offer_id>', methods=['GET'])
@login_required
def get_offer(offer_id):
    """Get a specific offer"""
    offer = Offer.query.get_or_404(offer_id)
    return jsonify(offer.to_dict())

@offer_bp.route('/offers/<int:offer_id>', methods=['PUT'])
@login_required
def update_offer(offer_id):
    """Update an offer (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    offer = Offer.query.get_or_404(offer_id)
    data = request.get_json()
    
    if data.get('name'):
        offer.name = data.get('name')
    if 'description' in data:
        offer.description = data.get('description')
    if 'category' in data:
        offer.category = data.get('category')
    if 'required_materials' in data:
        offer.required_materials = data.get('required_materials')
    
    db.session.commit()
    return jsonify(offer.to_dict())

@offer_bp.route('/offers/<int:offer_id>', methods=['DELETE'])
@login_required
def delete_offer(offer_id):
    """Delete an offer (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    offer = Offer.query.get_or_404(offer_id)
    db.session.delete(offer)
    db.session.commit()
    
    return '', 204
