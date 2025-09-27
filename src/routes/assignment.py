import os
import uuid
from datetime import datetime, date, time
from flask import Blueprint, jsonify, request, send_from_directory, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from src.models.assignment import Assignment
from src.models.school import School
from src.models.staff import Staff
from src.models.offer import Offer
from src.models.user import db

assignment_bp = Blueprint('assignment', __name__)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov', 'mp3', 'wav', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@assignment_bp.route('/assignments', methods=['GET'])
@login_required
def get_assignments():
    """Get assignments based on user role"""
    if current_user.is_admin:
        # Admin can see all assignments
        assignments = Assignment.query.all()
    else:
        # Regular users can only see their own assignments
        assignments = Assignment.query.filter_by(staff_id=current_user.id).all()
    
    return jsonify([assignment.to_dict() for assignment in assignments])

@assignment_bp.route('/assignments', methods=['POST'])
@login_required
def create_assignment():
    """Create a new assignment (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Validate required fields
    required_fields = ['date', 'start_time', 'end_time', 'school_id', 'staff_id', 'offer_id']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    try:
        # Parse date and time
        assignment_date = datetime.strptime(data.get('date'), '%Y-%m-%d').date()
        start_time = datetime.strptime(data.get('start_time'), '%H:%M').time()
        end_time = datetime.strptime(data.get('end_time'), '%H:%M').time()
        
        # Validate that referenced entities exist
        school = School.query.get(data.get('school_id'))
        staff = Staff.query.get(data.get('staff_id'))
        offer = Offer.query.get(data.get('offer_id'))
        
        if not school:
            return jsonify({'error': 'School not found'}), 404
        if not staff:
            return jsonify({'error': 'Staff member not found'}), 404
        if not offer:
            return jsonify({'error': 'Offer not found'}), 404
        
        assignment = Assignment(
            date=assignment_date,
            start_time=start_time,
            end_time=end_time,
            school_id=data.get('school_id'),
            staff_id=data.get('staff_id'),
            offer_id=data.get('offer_id'),
            status=data.get('status', 'geplant'),
            lesson_notes=data.get('lesson_notes', '')
        )
        
        db.session.add(assignment)
        db.session.commit()
        
        return jsonify(assignment.to_dict()), 201
        
    except ValueError as e:
        return jsonify({'error': f'Invalid date/time format: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Error creating assignment: {str(e)}'}), 500

@assignment_bp.route('/assignments/<int:assignment_id>', methods=['GET'])
@login_required
def get_assignment(assignment_id):
    """Get a specific assignment"""
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Check access permissions
    if not current_user.is_admin and assignment.staff_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify(assignment.to_dict())

@assignment_bp.route('/assignments/<int:assignment_id>', methods=['PUT'])
@login_required
def update_assignment(assignment_id):
    """Update an assignment"""
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Check access permissions
    if not current_user.is_admin and assignment.staff_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    
    try:
        # Only admin can change core assignment details
        if current_user.is_admin:
            if data.get('date'):
                assignment.date = datetime.strptime(data.get('date'), '%Y-%m-%d').date()
            if data.get('start_time'):
                assignment.start_time = datetime.strptime(data.get('start_time'), '%H:%M').time()
            if data.get('end_time'):
                assignment.end_time = datetime.strptime(data.get('end_time'), '%H:%M').time()
            if data.get('school_id'):
                assignment.school_id = data.get('school_id')
            if data.get('staff_id'):
                assignment.staff_id = data.get('staff_id')
            if data.get('offer_id'):
                assignment.offer_id = data.get('offer_id')
            if 'status' in data:
                assignment.status = data.get('status')
        
        # Both admin and assigned staff can update lesson notes
        if 'lesson_notes' in data:
            assignment.lesson_notes = data.get('lesson_notes')
        
        db.session.commit()
        return jsonify(assignment.to_dict())
        
    except ValueError as e:
        return jsonify({'error': f'Invalid date/time format: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Error updating assignment: {str(e)}'}), 500

@assignment_bp.route('/assignments/<int:assignment_id>', methods=['DELETE'])
@login_required
def delete_assignment(assignment_id):
    """Delete an assignment (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Delete associated files
    if assignment.attached_files:
        for file_path in assignment.attached_files:
            try:
                full_path = os.path.join(current_app.root_path, '..', file_path)
                if os.path.exists(full_path):
                    os.remove(full_path)
            except Exception as e:
                print(f"Error deleting file {file_path}: {e}")
    
    db.session.delete(assignment)
    db.session.commit()
    
    return '', 204

@assignment_bp.route('/assignments/<int:assignment_id>/upload', methods=['POST'])
@login_required
def upload_files(assignment_id):
    """Upload files for an assignment"""
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Check access permissions
    if not current_user.is_admin and assignment.staff_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    uploaded_files = []
    
    # Create uploads directory if it doesn't exist
    upload_dir = os.path.join(current_app.root_path, '..', 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    for file in files:
        if file and file.filename and allowed_file(file.filename):
            # Generate unique filename
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = os.path.join(upload_dir, unique_filename)
            
            try:
                file.save(file_path)
                # Store relative path
                relative_path = f"uploads/{unique_filename}"
                uploaded_files.append(relative_path)
            except Exception as e:
                return jsonify({'error': f'Error saving file {filename}: {str(e)}'}), 500
    
    if uploaded_files:
        # Add to existing files
        current_files = assignment.attached_files or []
        assignment.attached_files = current_files + uploaded_files
        db.session.commit()
    
    return jsonify({
        'message': f'Uploaded {len(uploaded_files)} files',
        'files': uploaded_files,
        'assignment': assignment.to_dict()
    }), 200

@assignment_bp.route('/assignments/<int:assignment_id>/files/<filename>')
@login_required
def download_file(assignment_id, filename):
    """Download a file from an assignment"""
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Check access permissions
    if not current_user.is_admin and assignment.staff_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    # Verify file belongs to this assignment
    file_path = f"uploads/{filename}"
    if not assignment.attached_files or file_path not in assignment.attached_files:
        return jsonify({'error': 'File not found'}), 404
    
    upload_dir = os.path.join(current_app.root_path, '..', 'uploads')
    return send_from_directory(upload_dir, filename)

@assignment_bp.route('/assignments/<int:assignment_id>/files/<filename>', methods=['DELETE'])
@login_required
def delete_file(assignment_id, filename):
    """Delete a file from an assignment"""
    assignment = Assignment.query.get_or_404(assignment_id)
    
    # Check access permissions (admin or assigned staff)
    if not current_user.is_admin and assignment.staff_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    file_path = f"uploads/{filename}"
    if not assignment.attached_files or file_path not in assignment.attached_files:
        return jsonify({'error': 'File not found'}), 404
    
    # Remove from database
    current_files = assignment.attached_files
    current_files.remove(file_path)
    assignment.attached_files = current_files
    
    # Delete physical file
    try:
        full_path = os.path.join(current_app.root_path, '..', 'uploads', filename)
        if os.path.exists(full_path):
            os.remove(full_path)
    except Exception as e:
        print(f"Error deleting file {filename}: {e}")
    
    db.session.commit()
    return '', 204

@assignment_bp.route('/my-assignments', methods=['GET'])
@login_required
def get_my_assignments():
    """Get assignments for the current user"""
    assignments = Assignment.query.filter_by(staff_id=current_user.id).all()
    return jsonify([assignment.to_dict() for assignment in assignments])

@assignment_bp.route('/dashboard', methods=['GET'])
@login_required
def get_dashboard():
    """Get dashboard data - upcoming assignments"""
    today = date.today()
    
    if current_user.is_admin:
        # Admin sees all upcoming assignments
        assignments = Assignment.query.filter(Assignment.date >= today).order_by(Assignment.date, Assignment.start_time).limit(20).all()
    else:
        # Staff sees only their upcoming assignments
        assignments = Assignment.query.filter(
            Assignment.staff_id == current_user.id,
            Assignment.date >= today
        ).order_by(Assignment.date, Assignment.start_time).limit(10).all()
    
    return jsonify({
        'upcoming_assignments': [assignment.to_dict() for assignment in assignments],
        'user': {
            'id': current_user.id,
            'name': current_user.name,
            'is_admin': current_user.is_admin
        }
    })
