from flask import Blueprint, request, jsonify, current_app, send_file
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime
from ..models.assignment import Assignment
from ..models.user import db

material_bp = Blueprint('material', __name__)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi', 'mp3', 'wav', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@material_bp.route('/api/assignments/<int:assignment_id>/materials', methods=['POST'])
@login_required
def upload_material(assignment_id):
    try:
        # Check if assignment exists and user has access
        assignment = Assignment.query.get_or_404(assignment_id)
        
        if not current_user.is_admin and assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung'}), 403

        if 'file' not in request.files:
            return jsonify({'error': 'Keine Datei ausgewählt'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Keine Datei ausgewählt'}), 400

        if file and allowed_file(file.filename):
            # Create unique filename
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            
            # Create upload directory if it doesn't exist
            upload_dir = os.path.join(current_app.root_path, '..', 'uploads', 'materials')
            os.makedirs(upload_dir, exist_ok=True)
            
            # Save file
            file_path = os.path.join(upload_dir, unique_filename)
            file.save(file_path)
            
            # Get additional metadata
            title = request.form.get('title', filename)
            description = request.form.get('description', '')
            category = request.form.get('category', 'general')
            
            # Save to database (we'll create a materials table)
            material_data = {
                'assignment_id': assignment_id,
                'filename': unique_filename,
                'original_filename': filename,
                'title': title,
                'description': description,
                'category': category,
                'file_path': file_path,
                'uploaded_by': current_user.id,
                'uploaded_at': datetime.utcnow()
            }
            
            # For now, store in assignment's materials field as JSON
            import json
            if assignment.materials:
                materials = json.loads(assignment.materials)
            else:
                materials = []
            
            materials.append(material_data)
            assignment.materials = json.dumps(materials)
            db.session.commit()
            
            return jsonify({
                'message': 'Material erfolgreich hochgeladen',
                'material': material_data
            })
        else:
            return jsonify({'error': 'Dateityp nicht erlaubt'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@material_bp.route('/api/assignments/<int:assignment_id>/materials', methods=['GET'])
@login_required
def get_materials(assignment_id):
    try:
        assignment = Assignment.query.get_or_404(assignment_id)
        
        if not current_user.is_admin and assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung'}), 403
        
        import json
        materials = json.loads(assignment.materials) if assignment.materials else []
        
        return jsonify(materials)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@material_bp.route('/api/materials/<filename>')
@login_required
def download_material(filename):
    try:
        upload_dir = os.path.join(current_app.root_path, '..', 'uploads', 'materials')
        file_path = os.path.join(upload_dir, filename)
        
        if os.path.exists(file_path):
            return send_file(file_path)
        else:
            return jsonify({'error': 'Datei nicht gefunden'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@material_bp.route('/api/materials/library', methods=['GET'])
@login_required
def get_material_library():
    try:
        # Get all materials from all assignments
        assignments = Assignment.query.all()
        all_materials = []
        
        import json
        for assignment in assignments:
            if assignment.materials:
                materials = json.loads(assignment.materials)
                for material in materials:
                    material['assignment_info'] = {
                        'id': assignment.id,
                        'school_name': assignment.school.name if assignment.school else 'Unbekannt',
                        'offer_name': assignment.offer.name if assignment.offer else 'Unbekannt',
                        'date': assignment.date.isoformat() if assignment.date else None
                    }
                    all_materials.append(material)
        
        # Group by category
        library = {}
        for material in all_materials:
            category = material.get('category', 'general')
            if category not in library:
                library[category] = []
            library[category].append(material)
        
        return jsonify(library)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@material_bp.route('/api/materials/<material_id>', methods=['DELETE'])
@login_required
def delete_material(material_id):
    try:
        # Find and delete material from assignment
        assignments = Assignment.query.all()
        
        import json
        for assignment in assignments:
            if assignment.materials:
                materials = json.loads(assignment.materials)
                updated_materials = [m for m in materials if m.get('id') != material_id]
                
                if len(updated_materials) != len(materials):
                    # Material found and removed
                    assignment.materials = json.dumps(updated_materials)
                    db.session.commit()
                    
                    # Also delete physical file
                    for material in materials:
                        if material.get('id') == material_id:
                            file_path = material.get('file_path')
                            if file_path and os.path.exists(file_path):
                                os.remove(file_path)
                            break
                    
                    return jsonify({'message': 'Material gelöscht'})
        
        return jsonify({'error': 'Material nicht gefunden'}), 404
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
