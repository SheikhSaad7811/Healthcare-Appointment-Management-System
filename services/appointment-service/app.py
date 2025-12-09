"""
Appointment Service - Healthcare Appointment Management System
Version: 2.0.0
Handles appointment scheduling, conflict resolution, and telemedicine sessions
"""

from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# In-memory database
appointments_db = {}
appointment_id_counter = 1

# Appointment types (NEW in v2.0)
APPOINTMENT_TYPES = ['in-person', 'telemedicine', 'emergency']

def check_scheduling_conflict(doctor_id, appointment_time, duration=30):
    """
    Check for scheduling conflicts (FIXED in v2.0)
    Previous bug: didn't account for appointment duration overlap
    """
    appointment_datetime = datetime.fromisoformat(appointment_time)
    appointment_end = appointment_datetime + timedelta(minutes=duration)
    
    for apt in appointments_db.values():
        if apt['doctor_id'] == doctor_id and apt['status'] != 'cancelled':
            existing_start = datetime.fromisoformat(apt['appointment_time'])
            existing_end = existing_start + timedelta(minutes=apt.get('duration', 30))
            
            # Check for overlap (FIXED algorithm)
            if (appointment_datetime < existing_end and appointment_end > existing_start):
                return True, apt['id']
    
    return False, None

@app.route('/', methods=['GET'])
def root():
    """Root endpoint with service information"""
    return jsonify({
        'service': 'appointment-service',
        'version': '2.0.0',
        'status': 'running',
        'description': 'Healthcare Appointment Scheduling Service',
        'endpoints': {
            'health': '/health',
            'appointments': '/api/v2/appointments',
            'appointment_by_id': '/api/v2/appointments/{id}',
            'cancel': '/api/v2/appointments/{id}/cancel',
            'check_conflicts': '/api/v2/appointments/check-conflicts'
        },
        'features': ['In-person appointments', 'Telemedicine', 'Emergency scheduling'],
        'documentation': 'See /health for health check'
    }), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'appointment-service',
        'version': '2.0.0',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/v2/appointments', methods=['GET'])
def get_appointments():
    """Get all appointments with optional filters"""
    patient_id = request.args.get('patient_id', type=int)
    doctor_id = request.args.get('doctor_id', type=int)
    status = request.args.get('status')
    appointment_type = request.args.get('type')
    
    appointments = list(appointments_db.values())
    
    # Apply filters
    if patient_id:
        appointments = [a for a in appointments if a['patient_id'] == patient_id]
    if doctor_id:
        appointments = [a for a in appointments if a['doctor_id'] == doctor_id]
    if status:
        appointments = [a for a in appointments if a['status'] == status]
    if appointment_type:
        appointments = [a for a in appointments if a.get('type') == appointment_type]
    
    return jsonify({
        'success': True,
        'data': appointments,
        'count': len(appointments)
    }), 200

@app.route('/api/v2/appointments/<int:appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    """Get a specific appointment"""
    appointment = appointments_db.get(appointment_id)
    if not appointment:
        return jsonify({
            'success': False,
            'error': 'Appointment not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': appointment
    }), 200

@app.route('/api/v2/appointments', methods=['POST'])
def create_appointment():
    """Create a new appointment"""
    global appointment_id_counter
    
    data = request.get_json()
    
    # Validation
    required_fields = ['patient_id', 'doctor_id', 'appointment_time', 'reason']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    appointment_type = data.get('type', 'in-person')
    if appointment_type not in APPOINTMENT_TYPES:
        return jsonify({
            'success': False,
            'error': f'Invalid appointment type. Must be one of: {APPOINTMENT_TYPES}'
        }), 400
    
    # Check for scheduling conflicts (FIXED in v2.0)
    duration = data.get('duration', 30)
    has_conflict, conflict_id = check_scheduling_conflict(
        data['doctor_id'], 
        data['appointment_time'],
        duration
    )
    
    if has_conflict:
        return jsonify({
            'success': False,
            'error': 'Scheduling conflict detected',
            'conflict_with': conflict_id,
            'message': 'This time slot overlaps with an existing appointment'
        }), 409
    
    # Create appointment
    appointment = {
        'id': appointment_id_counter,
        'patient_id': data['patient_id'],
        'doctor_id': data['doctor_id'],
        'appointment_time': data['appointment_time'],
        'duration': duration,
        'reason': data['reason'],
        'type': appointment_type,  # NEW in v2.0
        'telemedicine_link': data.get('telemedicine_link', ''),  # NEW in v2.0
        'status': 'scheduled',
        'notes': data.get('notes', ''),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    appointments_db[appointment_id_counter] = appointment
    appointment_id_counter += 1
    
    return jsonify({
        'success': True,
        'data': appointment,
        'message': 'Appointment created successfully'
    }), 201

@app.route('/api/v2/appointments/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    """Update appointment details"""
    appointment = appointments_db.get(appointment_id)
    if not appointment:
        return jsonify({
            'success': False,
            'error': 'Appointment not found'
        }), 404
    
    data = request.get_json()
    
    # If rescheduling, check for conflicts
    if 'appointment_time' in data or 'duration' in data:
        new_time = data.get('appointment_time', appointment['appointment_time'])
        new_duration = data.get('duration', appointment['duration'])
        
        # Temporarily remove current appointment from conflict check
        temp_appointment = appointments_db.pop(appointment_id)
        has_conflict, conflict_id = check_scheduling_conflict(
            appointment['doctor_id'], 
            new_time,
            new_duration
        )
        appointments_db[appointment_id] = temp_appointment
        
        if has_conflict:
            return jsonify({
                'success': False,
                'error': 'Scheduling conflict detected',
                'conflict_with': conflict_id
            }), 409
    
    # Update fields
    updatable_fields = ['appointment_time', 'duration', 'reason', 'type', 
                        'telemedicine_link', 'status', 'notes']
    for field in updatable_fields:
        if field in data:
            appointment[field] = data[field]
    
    appointment['updated_at'] = datetime.now().isoformat()
    appointments_db[appointment_id] = appointment
    
    return jsonify({
        'success': True,
        'data': appointment,
        'message': 'Appointment updated successfully'
    }), 200

@app.route('/api/v2/appointments/<int:appointment_id>/cancel', methods=['POST'])
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    appointment = appointments_db.get(appointment_id)
    if not appointment:
        return jsonify({
            'success': False,
            'error': 'Appointment not found'
        }), 404
    
    appointment['status'] = 'cancelled'
    appointment['updated_at'] = datetime.now().isoformat()
    
    return jsonify({
        'success': True,
        'data': appointment,
        'message': 'Appointment cancelled successfully'
    }), 200

@app.route('/api/v2/appointments/check-conflicts', methods=['POST'])
def check_conflicts():
    """Check for scheduling conflicts (NEW in v2.0)"""
    data = request.get_json()
    
    required_fields = ['doctor_id', 'appointment_time']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    duration = data.get('duration', 30)
    has_conflict, conflict_id = check_scheduling_conflict(
        data['doctor_id'],
        data['appointment_time'],
        duration
    )
    
    return jsonify({
        'success': True,
        'has_conflict': has_conflict,
        'conflict_appointment_id': conflict_id,
        'available': not has_conflict
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5002))
    app.run(host='0.0.0.0', port=port, debug=True)
