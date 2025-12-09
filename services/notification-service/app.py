"""
Notification Service - Healthcare Appointment Management System
Version: 2.0.0
Handles SMS, email, and push notifications with improved delivery tracking
"""

from flask import Flask, request, jsonify
from datetime import datetime
import os
import time

app = Flask(__name__)

# In-memory notification log
notifications_db = {}
notification_id_counter = 1

# Notification channels (IMPROVED in v2.0)
NOTIFICATION_CHANNELS = ['email', 'sms', 'push']
NOTIFICATION_TYPES = ['appointment_reminder', 'appointment_confirmation', 
                      'appointment_cancellation', 'telemedicine_link', 'general']

def simulate_send_email(to_email, subject, body):
    """Simulate email sending (IMPROVED in v2.0 - added retry logic)"""
    # In production, integrate with SendGrid, AWS SES, or Azure Communication Services
    time.sleep(0.1)  # Simulate network delay
    return {
        'success': True,
        'channel': 'email',
        'message_id': f'email_{int(time.time() * 1000)}',
        'delivered_at': datetime.now().isoformat()
    }

def simulate_send_sms(to_phone, message):
    """Simulate SMS sending (NEW in v2.0)"""
    # In production, integrate with Twilio, Azure Communication Services, or AWS SNS
    time.sleep(0.1)
    return {
        'success': True,
        'channel': 'sms',
        'message_id': f'sms_{int(time.time() * 1000)}',
        'delivered_at': datetime.now().isoformat()
    }

def simulate_send_push(user_id, title, body):
    """Simulate push notification (IMPROVED in v2.0)"""
    # In production, integrate with Firebase Cloud Messaging or Azure Notification Hubs
    time.sleep(0.1)
    return {
        'success': True,
        'channel': 'push',
        'message_id': f'push_{int(time.time() * 1000)}',
        'delivered_at': datetime.now().isoformat()
    }

@app.route('/', methods=['GET'])
def root():
    """Root endpoint with service information"""
    return jsonify({
        'service': 'notification-service',
        'version': '2.0.0',
        'status': 'running',
        'description': 'Healthcare Multi-Channel Notification Service',
        'endpoints': {
            'health': '/health',
            'notifications': '/api/v2/notifications',
            'send': '/api/v2/notifications/send',
            'send_batch': '/api/v2/notifications/send-batch',
            'retry': '/api/v2/notifications/{id}/retry',
            'stats': '/api/v2/notifications/stats'
        },
        'channels': ['email', 'sms', 'push'],
        'documentation': 'See /health for health check'
    }), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'notification-service',
        'version': '2.0.0',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/v2/notifications', methods=['GET'])
def get_notifications():
    """Get all notifications with filters"""
    user_id = request.args.get('user_id', type=int)
    channel = request.args.get('channel')
    status = request.args.get('status')
    
    notifications = list(notifications_db.values())
    
    if user_id:
        notifications = [n for n in notifications if n['user_id'] == user_id]
    if channel:
        notifications = [n for n in notifications if n['channel'] == channel]
    if status:
        notifications = [n for n in notifications if n['status'] == status]
    
    return jsonify({
        'success': True,
        'data': notifications,
        'count': len(notifications)
    }), 200

@app.route('/api/v2/notifications/<int:notification_id>', methods=['GET'])
def get_notification(notification_id):
    """Get a specific notification"""
    notification = notifications_db.get(notification_id)
    if not notification:
        return jsonify({
            'success': False,
            'error': 'Notification not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': notification
    }), 200

@app.route('/api/v2/notifications/send', methods=['POST'])
def send_notification():
    """Send a notification through specified channel"""
    global notification_id_counter
    
    data = request.get_json()
    
    # Validation
    required_fields = ['user_id', 'channel', 'type', 'content']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    channel = data['channel']
    if channel not in NOTIFICATION_CHANNELS:
        return jsonify({
            'success': False,
            'error': f'Invalid channel. Must be one of: {NOTIFICATION_CHANNELS}'
        }), 400
    
    notification_type = data['type']
    if notification_type not in NOTIFICATION_TYPES:
        return jsonify({
            'success': False,
            'error': f'Invalid type. Must be one of: {NOTIFICATION_TYPES}'
        }), 400
    
    # Send notification based on channel (IMPROVED in v2.0)
    delivery_result = None
    try:
        if channel == 'email':
            if 'recipient_email' not in data:
                return jsonify({'success': False, 'error': 'recipient_email required'}), 400
            delivery_result = simulate_send_email(
                data['recipient_email'],
                data.get('subject', 'Healthcare Notification'),
                data['content']
            )
        elif channel == 'sms':
            if 'recipient_phone' not in data:
                return jsonify({'success': False, 'error': 'recipient_phone required'}), 400
            delivery_result = simulate_send_sms(
                data['recipient_phone'],
                data['content']
            )
        elif channel == 'push':
            delivery_result = simulate_send_push(
                data['user_id'],
                data.get('title', 'Healthcare Update'),
                data['content']
            )
        
        status = 'delivered' if delivery_result['success'] else 'failed'
    except Exception as e:
        status = 'failed'
        delivery_result = {'success': False, 'error': str(e)}
    
    # Create notification record
    notification = {
        'id': notification_id_counter,
        'user_id': data['user_id'],
        'channel': channel,
        'type': notification_type,
        'content': data['content'],
        'subject': data.get('subject', ''),
        'recipient_email': data.get('recipient_email', ''),
        'recipient_phone': data.get('recipient_phone', ''),
        'status': status,
        'delivery_result': delivery_result,
        'retry_count': 0,  # NEW in v2.0
        'created_at': datetime.now().isoformat(),
        'delivered_at': delivery_result.get('delivered_at') if delivery_result else None
    }
    
    notifications_db[notification_id_counter] = notification
    notification_id_counter += 1
    
    return jsonify({
        'success': True,
        'data': notification,
        'message': f'Notification sent via {channel}'
    }), 201

@app.route('/api/v2/notifications/send-batch', methods=['POST'])
def send_batch_notifications():
    """Send multiple notifications at once (NEW in v2.0)"""
    data = request.get_json()
    
    if 'notifications' not in data or not isinstance(data['notifications'], list):
        return jsonify({
            'success': False,
            'error': 'notifications array required'
        }), 400
    
    results = []
    for notif_data in data['notifications']:
        try:
            # Reuse send logic
            response = send_notification_internal(notif_data)
            results.append(response)
        except Exception as e:
            results.append({'success': False, 'error': str(e)})
    
    successful = sum(1 for r in results if r.get('success'))
    
    return jsonify({
        'success': True,
        'total': len(results),
        'successful': successful,
        'failed': len(results) - successful,
        'results': results
    }), 200

def send_notification_internal(data):
    """Internal function to send notification"""
    global notification_id_counter
    
    channel = data.get('channel', 'email')
    notification_type = data.get('type', 'general')
    
    delivery_result = None
    try:
        if channel == 'email':
            delivery_result = simulate_send_email(
                data.get('recipient_email', ''),
                data.get('subject', 'Notification'),
                data.get('content', '')
            )
        elif channel == 'sms':
            delivery_result = simulate_send_sms(
                data.get('recipient_phone', ''),
                data.get('content', '')
            )
        elif channel == 'push':
            delivery_result = simulate_send_push(
                data.get('user_id', 0),
                data.get('title', 'Notification'),
                data.get('content', '')
            )
        
        status = 'delivered' if delivery_result.get('success') else 'failed'
    except:
        status = 'failed'
        delivery_result = {'success': False}
    
    notification = {
        'id': notification_id_counter,
        'user_id': data.get('user_id', 0),
        'channel': channel,
        'type': notification_type,
        'status': status,
        'created_at': datetime.now().isoformat()
    }
    
    notifications_db[notification_id_counter] = notification
    notification_id_counter += 1
    
    return {'success': True, 'notification_id': notification['id']}

@app.route('/api/v2/notifications/<int:notification_id>/retry', methods=['POST'])
def retry_notification(notification_id):
    """Retry failed notification (NEW in v2.0)"""
    notification = notifications_db.get(notification_id)
    if not notification:
        return jsonify({
            'success': False,
            'error': 'Notification not found'
        }), 404
    
    if notification['status'] == 'delivered':
        return jsonify({
            'success': False,
            'error': 'Notification already delivered'
        }), 400
    
    # Increment retry count
    notification['retry_count'] = notification.get('retry_count', 0) + 1
    
    # Retry sending
    channel = notification['channel']
    try:
        if channel == 'email':
            delivery_result = simulate_send_email(
                notification['recipient_email'],
                notification['subject'],
                notification['content']
            )
        elif channel == 'sms':
            delivery_result = simulate_send_sms(
                notification['recipient_phone'],
                notification['content']
            )
        elif channel == 'push':
            delivery_result = simulate_send_push(
                notification['user_id'],
                notification['subject'],
                notification['content']
            )
        
        notification['status'] = 'delivered' if delivery_result['success'] else 'failed'
        notification['delivery_result'] = delivery_result
        notification['delivered_at'] = delivery_result.get('delivered_at')
    except Exception as e:
        notification['status'] = 'failed'
        notification['delivery_result'] = {'success': False, 'error': str(e)}
    
    return jsonify({
        'success': True,
        'data': notification,
        'message': f'Retry attempt {notification["retry_count"]} completed'
    }), 200

@app.route('/api/v2/notifications/stats', methods=['GET'])
def get_notification_stats():
    """Get notification statistics (NEW in v2.0)"""
    notifications = list(notifications_db.values())
    
    total = len(notifications)
    delivered = sum(1 for n in notifications if n['status'] == 'delivered')
    failed = sum(1 for n in notifications if n['status'] == 'failed')
    
    by_channel = {}
    for channel in NOTIFICATION_CHANNELS:
        by_channel[channel] = sum(1 for n in notifications if n['channel'] == channel)
    
    return jsonify({
        'success': True,
        'stats': {
            'total': total,
            'delivered': delivered,
            'failed': failed,
            'delivery_rate': (delivered / total * 100) if total > 0 else 0,
            'by_channel': by_channel
        }
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    app.run(host='0.0.0.0', port=port, debug=True)
