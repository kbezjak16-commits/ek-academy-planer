from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
import uuid
import json
from datetime import datetime
from ..models.assignment import Assignment
from ..models.user import db

checkin_bp = Blueprint('checkin', __name__)

ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

@checkin_bp.route('/api/assignments/<int:assignment_id>/checkin', methods=['POST'])
@login_required
def checkin(assignment_id):
    try:
        assignment = Assignment.query.get_or_404(assignment_id)
        
        # Check if user is assigned to this assignment
        if assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung für diesen Einsatz'}), 403
        
        data = request.get_json()
        
        # Get GPS coordinates
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        
        # Create check-in record
        checkin_data = {
            'type': 'checkin',
            'timestamp': datetime.utcnow().isoformat(),
            'user_id': current_user.id,
            'user_name': current_user.name,
            'latitude': latitude,
            'longitude': longitude,
            'notes': data.get('notes', ''),
            'weather': data.get('weather', ''),
            'participants_count': data.get('participants_count', 0)
        }
        
        # Update assignment with check-in data
        if assignment.checkin_data:
            checkin_records = json.loads(assignment.checkin_data)
        else:
            checkin_records = []
        
        checkin_records.append(checkin_data)
        assignment.checkin_data = json.dumps(checkin_records)
        assignment.status = 'in_progress'
        
        db.session.commit()
        
        return jsonify({
            'message': 'Check-in erfolgreich',
            'checkin_time': checkin_data['timestamp']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@checkin_bp.route('/api/assignments/<int:assignment_id>/checkout', methods=['POST'])
@login_required
def checkout(assignment_id):
    try:
        assignment = Assignment.query.get_or_404(assignment_id)
        
        if assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung für diesen Einsatz'}), 403
        
        data = request.get_json()
        
        # Create check-out record
        checkout_data = {
            'type': 'checkout',
            'timestamp': datetime.utcnow().isoformat(),
            'user_id': current_user.id,
            'user_name': current_user.name,
            'feedback_positive': data.get('feedback_positive', ''),
            'feedback_negative': data.get('feedback_negative', ''),
            'feedback_suggestions': data.get('feedback_suggestions', ''),
            'rating': data.get('rating', 0),
            'participants_final': data.get('participants_final', 0),
            'materials_used': data.get('materials_used', []),
            'next_time_notes': data.get('next_time_notes', '')
        }
        
        # Update assignment with check-out data
        if assignment.checkin_data:
            checkin_records = json.loads(assignment.checkin_data)
        else:
            checkin_records = []
        
        checkin_records.append(checkout_data)
        assignment.checkin_data = json.dumps(checkin_records)
        assignment.status = 'completed'
        
        db.session.commit()
        
        return jsonify({
            'message': 'Check-out erfolgreich',
            'checkout_time': checkout_data['timestamp']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@checkin_bp.route('/api/assignments/<int:assignment_id>/upload-photo', methods=['POST'])
@login_required
def upload_photo(assignment_id):
    try:
        assignment = Assignment.query.get_or_404(assignment_id)
        
        if assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung für diesen Einsatz'}), 403
        
        if 'photo' not in request.files:
            return jsonify({'error': 'Kein Foto ausgewählt'}), 400
        
        file = request.files['photo']
        if file.filename == '':
            return jsonify({'error': 'Kein Foto ausgewählt'}), 400
        
        if file and allowed_image(file.filename):
            # Create unique filename
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            
            # Create upload directory
            upload_dir = os.path.join(current_app.root_path, '..', 'uploads', 'photos')
            os.makedirs(upload_dir, exist_ok=True)
            
            # Save file
            file_path = os.path.join(upload_dir, unique_filename)
            file.save(file_path)
            
            # Get metadata
            caption = request.form.get('caption', '')
            photo_type = request.form.get('type', 'activity')  # activity, setup, group, etc.
            
            # Save photo data
            photo_data = {
                'filename': unique_filename,
                'original_filename': filename,
                'caption': caption,
                'type': photo_type,
                'uploaded_at': datetime.utcnow().isoformat(),
                'uploaded_by': current_user.id,
                'file_path': file_path
            }
            
            # Update assignment with photo data
            if assignment.photos:
                photos = json.loads(assignment.photos)
            else:
                photos = []
            
            photos.append(photo_data)
            assignment.photos = json.dumps(photos)
            
            db.session.commit()
            
            return jsonify({
                'message': 'Foto erfolgreich hochgeladen',
                'photo': photo_data
            })
        else:
            return jsonify({'error': 'Nur Bilddateien erlaubt'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@checkin_bp.route('/api/assignments/<int:assignment_id>/photos', methods=['GET'])
@login_required
def get_photos(assignment_id):
    try:
        assignment = Assignment.query.get_or_404(assignment_id)
        
        if not current_user.is_admin and assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung'}), 403
        
        photos = json.loads(assignment.photos) if assignment.photos else []
        
        return jsonify(photos)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@checkin_bp.route('/api/assignments/<int:assignment_id>/status', methods=['GET'])
@login_required
def get_assignment_status(assignment_id):
    try:
        assignment = Assignment.query.get_or_404(assignment_id)
        
        if not current_user.is_admin and assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung'}), 403
        
        checkin_records = json.loads(assignment.checkin_data) if assignment.checkin_data else []
        photos = json.loads(assignment.photos) if assignment.photos else []
        
        # Determine current status
        has_checkin = any(record['type'] == 'checkin' for record in checkin_records)
        has_checkout = any(record['type'] == 'checkout' for record in checkin_records)
        
        status = 'planned'
        if has_checkout:
            status = 'completed'
        elif has_checkin:
            status = 'in_progress'
        
        return jsonify({
            'status': status,
            'has_checkin': has_checkin,
            'has_checkout': has_checkout,
            'checkin_records': checkin_records,
            'photos_count': len(photos),
            'last_activity': checkin_records[-1]['timestamp'] if checkin_records else None
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@checkin_bp.route('/api/my-assignments/today', methods=['GET'])
@login_required
def get_todays_assignments():
    try:
        from datetime import date
        today = date.today()
        
        assignments = Assignment.query.filter(
            Assignment.staff_id == current_user.id,
            Assignment.date == today
        ).all()
        
        result = []
        for assignment in assignments:
            checkin_records = json.loads(assignment.checkin_data) if assignment.checkin_data else []
            
            has_checkin = any(record['type'] == 'checkin' for record in checkin_records)
            has_checkout = any(record['type'] == 'checkout' for record in checkin_records)
            
            status = 'planned'
            if has_checkout:
                status = 'completed'
            elif has_checkin:
                status = 'in_progress'
            
            result.append({
                'id': assignment.id,
                'school_name': assignment.school.name if assignment.school else 'Unbekannt',
                'offer_name': assignment.offer.name if assignment.offer else 'Unbekannt',
                'start_time': assignment.start_time.strftime('%H:%M') if assignment.start_time else '',
                'end_time': assignment.end_time.strftime('%H:%M') if assignment.end_time else '',
                'status': status,
                'has_checkin': has_checkin,
                'has_checkout': has_checkout,
                'instructions': assignment.instructions or ''
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
