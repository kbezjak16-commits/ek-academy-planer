from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
import requests
import json
from datetime import datetime, timedelta
from ..models.assignment import Assignment
from ..models.staff import Staff
from ..models.user import db

notifications_bp = Blueprint('notifications', __name__)

# WhatsApp API configuration (using a service like Twilio or similar)
WHATSAPP_API_URL = "https://api.whatsapp.com/send"  # This would be replaced with actual API
SMS_API_URL = "https://api.sms-service.com/send"    # This would be replaced with actual API

def send_whatsapp_message(phone_number, message):
    """Send WhatsApp message using API"""
    try:
        # This is a placeholder - in production you'd use Twilio or similar
        # For now, we'll just log the message
        print(f"WhatsApp to {phone_number}: {message}")
        
        # In production:
        # response = requests.post(WHATSAPP_API_URL, {
        #     'phone': phone_number,
        #     'message': message,
        #     'api_key': current_app.config.get('WHATSAPP_API_KEY')
        # })
        
        return True
    except Exception as e:
        print(f"WhatsApp send failed: {e}")
        return False

def send_sms_message(phone_number, message):
    """Send SMS message using API"""
    try:
        # This is a placeholder - in production you'd use Twilio or similar
        print(f"SMS to {phone_number}: {message}")
        
        # In production:
        # response = requests.post(SMS_API_URL, {
        #     'phone': phone_number,
        #     'message': message,
        #     'api_key': current_app.config.get('SMS_API_KEY')
        # })
        
        return True
    except Exception as e:
        print(f"SMS send failed: {e}")
        return False

def send_email_notification(email, subject, message):
    """Send email notification"""
    try:
        # This is a placeholder - in production you'd use SendGrid, Mailgun, etc.
        print(f"Email to {email}: {subject} - {message}")
        
        # In production:
        # import smtplib
        # from email.mime.text import MIMEText
        # ... email sending logic
        
        return True
    except Exception as e:
        print(f"Email send failed: {e}")
        return False

@notifications_bp.route('/api/notifications/send-reminder', methods=['POST'])
@login_required
def send_assignment_reminder():
    """Send reminder for specific assignment"""
    try:
        if not current_user.is_admin:
            return jsonify({'error': 'Keine Berechtigung'}), 403
        
        data = request.get_json()
        assignment_id = data.get('assignment_id')
        notification_type = data.get('type', 'whatsapp')  # whatsapp, sms, email
        
        assignment = Assignment.query.get_or_404(assignment_id)
        staff_member = assignment.staff
        
        if not staff_member:
            return jsonify({'error': 'Kein Mitarbeiter zugeordnet'}), 400
        
        # Create reminder message
        message = f"""
🏫 EK Academy Einsatz-Erinnerung

📅 Datum: {assignment.date.strftime('%d.%m.%Y')}
⏰ Zeit: {assignment.start_time.strftime('%H:%M')} - {assignment.end_time.strftime('%H:%M')}
🏫 Schule: {assignment.school.name}
📋 Angebot: {assignment.offer.name}

{assignment.instructions if assignment.instructions else ''}

Viel Erfolg! 💪
EK Academy Team
        """.strip()
        
        success = False
        
        if notification_type == 'whatsapp' and staff_member.phone:
            success = send_whatsapp_message(staff_member.phone, message)
        elif notification_type == 'sms' and staff_member.phone:
            success = send_sms_message(staff_member.phone, message)
        elif notification_type == 'email':
            subject = f"Einsatz-Erinnerung: {assignment.school.name} am {assignment.date.strftime('%d.%m.%Y')}"
            success = send_email_notification(staff_member.email, subject, message)
        
        if success:
            # Log notification
            notification_log = {
                'type': notification_type,
                'sent_at': datetime.utcnow().isoformat(),
                'sent_by': current_user.id,
                'recipient': staff_member.id,
                'message': message,
                'status': 'sent'
            }
            
            # Store in assignment notifications
            if assignment.notifications:
                notifications = json.loads(assignment.notifications)
            else:
                notifications = []
            
            notifications.append(notification_log)
            assignment.notifications = json.dumps(notifications)
            db.session.commit()
            
            return jsonify({'message': f'{notification_type.title()} erfolgreich gesendet'})
        else:
            return jsonify({'error': f'{notification_type.title()} konnte nicht gesendet werden'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/api/notifications/send-bulk-reminders', methods=['POST'])
@login_required
def send_bulk_reminders():
    """Send reminders for all assignments in the next 24 hours"""
    try:
        if not current_user.is_admin:
            return jsonify({'error': 'Keine Berechtigung'}), 403
        
        data = request.get_json()
        notification_type = data.get('type', 'whatsapp')
        hours_ahead = data.get('hours_ahead', 24)
        
        # Get assignments in the next X hours
        now = datetime.utcnow()
        future_time = now + timedelta(hours=hours_ahead)
        
        assignments = Assignment.query.filter(
            Assignment.date >= now.date(),
            Assignment.date <= future_time.date()
        ).all()
        
        sent_count = 0
        failed_count = 0
        
        for assignment in assignments:
            if not assignment.staff or not assignment.staff.phone:
                failed_count += 1
                continue
            
            # Check if reminder already sent today
            if assignment.notifications:
                notifications = json.loads(assignment.notifications)
                today_notifications = [n for n in notifications 
                                     if n.get('sent_at', '').startswith(now.date().isoformat())]
                if today_notifications:
                    continue  # Already sent today
            
            # Create and send reminder
            message = f"""
🏫 EK Academy Einsatz-Erinnerung

📅 Morgen: {assignment.date.strftime('%d.%m.%Y')}
⏰ Zeit: {assignment.start_time.strftime('%H:%M')} - {assignment.end_time.strftime('%H:%M')}
🏫 Schule: {assignment.school.name}
📋 Angebot: {assignment.offer.name}

Nicht vergessen! 😊
EK Academy Team
            """.strip()
            
            success = False
            if notification_type == 'whatsapp':
                success = send_whatsapp_message(assignment.staff.phone, message)
            elif notification_type == 'sms':
                success = send_sms_message(assignment.staff.phone, message)
            
            if success:
                sent_count += 1
                
                # Log notification
                notification_log = {
                    'type': notification_type,
                    'sent_at': datetime.utcnow().isoformat(),
                    'sent_by': current_user.id,
                    'recipient': assignment.staff.id,
                    'message': message,
                    'status': 'sent',
                    'bulk_reminder': True
                }
                
                if assignment.notifications:
                    notifications = json.loads(assignment.notifications)
                else:
                    notifications = []
                
                notifications.append(notification_log)
                assignment.notifications = json.dumps(notifications)
            else:
                failed_count += 1
        
        db.session.commit()
        
        return jsonify({
            'message': f'{sent_count} Erinnerungen gesendet, {failed_count} fehlgeschlagen',
            'sent': sent_count,
            'failed': failed_count
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/api/notifications/checkin-alert', methods=['POST'])
@login_required
def send_checkin_alert():
    """Send check-in confirmation to admin"""
    try:
        data = request.get_json()
        assignment_id = data.get('assignment_id')
        
        assignment = Assignment.query.get_or_404(assignment_id)
        
        if assignment.staff_id != current_user.id:
            return jsonify({'error': 'Keine Berechtigung'}), 403
        
        # Send notification to all admins
        admins = Staff.query.filter_by(is_admin=True).all()
        
        message = f"""
✅ Check-in Bestätigung

👤 Mitarbeiter: {current_user.name}
🏫 Schule: {assignment.school.name}
📋 Angebot: {assignment.offer.name}
⏰ Zeit: {datetime.now().strftime('%H:%M')}

Einsatz gestartet! 🚀
        """.strip()
        
        sent_count = 0
        for admin in admins:
            if admin.phone:
                if send_whatsapp_message(admin.phone, message):
                    sent_count += 1
        
        return jsonify({
            'message': f'Check-in Benachrichtigung an {sent_count} Admins gesendet'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/api/notifications/settings', methods=['GET', 'POST'])
@login_required
def notification_settings():
    """Get or update notification settings for user"""
    try:
        if request.method == 'GET':
            # Get current settings
            settings = {
                'whatsapp_enabled': True,
                'sms_enabled': True,
                'email_enabled': True,
                'reminder_24h': True,
                'reminder_2h': True,
                'checkin_alerts': current_user.is_admin,
                'weekly_reports': current_user.is_admin
            }
            
            # In production, these would be stored in user preferences
            return jsonify(settings)
        
        else:
            # Update settings
            data = request.get_json()
            
            # In production, save these to user preferences table
            # For now, just return success
            
            return jsonify({'message': 'Einstellungen gespeichert'})
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notifications_bp.route('/api/notifications/test', methods=['POST'])
@login_required
def test_notification():
    """Send test notification"""
    try:
        if not current_user.is_admin:
            return jsonify({'error': 'Keine Berechtigung'}), 403
        
        data = request.get_json()
        notification_type = data.get('type', 'whatsapp')
        recipient = data.get('recipient', current_user.phone)
        
        message = """
🧪 Test-Nachricht von EK Academy

Dies ist eine Test-Nachricht um zu überprüfen, ob die Benachrichtigungen funktionieren.

✅ System funktioniert!
EK Academy Team
        """.strip()
        
        success = False
        if notification_type == 'whatsapp':
            success = send_whatsapp_message(recipient, message)
        elif notification_type == 'sms':
            success = send_sms_message(recipient, message)
        elif notification_type == 'email':
            success = send_email_notification(recipient, "Test-Nachricht", message)
        
        if success:
            return jsonify({'message': f'Test-{notification_type} erfolgreich gesendet'})
        else:
            return jsonify({'error': f'Test-{notification_type} fehlgeschlagen'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500
