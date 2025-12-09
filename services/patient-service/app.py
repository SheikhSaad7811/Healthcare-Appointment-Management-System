"""
Patient Service - Healthcare Appointment Management System
Version: 2.0.0
Manages patient records, profiles, and medical history
DATABASE INTEGRATED: PostgreSQL
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import os
import time
from database import Patient, SessionLocal, init_db

app = Flask(__name__)
CORS(app)

# Initialize database on startup
def initialize_database():
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            init_db()
            print(f"✅ Database initialized successfully")
            return
        except Exception as e:
            print(f"⚠️  Database connection attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                print("❌ Failed to connect to database after multiple attempts")

initialize_database()

@app.route('/', methods=['GET'])
def root():
    """Root endpoint - Dashboard UI"""
    endpoints = [
        {'method': 'GET', 'path': '/health', 'description': 'Health check endpoint'},
        {'method': 'GET', 'path': '/api/v2/patients', 'description': 'Get all patients'},
        {'method': 'POST', 'path': '/api/v2/patients', 'description': 'Create new patient'},
        {'method': 'GET', 'path': '/api/v2/patients/{id}', 'description': 'Get patient by ID'},
        {'method': 'PUT', 'path': '/api/v2/patients/{id}', 'description': 'Update patient'},
        {'method': 'DELETE', 'path': '/api/v2/patients/{id}', 'description': 'Delete patient'},
        {'method': 'GET', 'path': '/api/v2/patients/{id}/telemedicine', 'description': 'Check telemedicine eligibility'},
    ]
    
    return render_template('dashboard.html',
        service_name='Patient Service',
        version='2.0.0',
        description='Healthcare Patient Management with PostgreSQL Database',
        data_title='Patient Records',
        data_endpoint='/patients',
        table_name='patients',
        endpoints=endpoints
    )

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'patient-service',
        'version': '2.0.0',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/v2/patients', methods=['GET'])
def get_patients():
    """Get all patients from PostgreSQL"""
    db = SessionLocal()
    try:
        patients = db.query(Patient).all()
        return jsonify({
            'success': True,
            'data': [p.to_dict() for p in patients],
            'count': len(patients)
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
    finally:
        db.close()

@app.route('/api/v2/patients/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get a specific patient by ID from PostgreSQL"""
    db = SessionLocal()
    try:
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            return jsonify({
                'success': False,
                'error': 'Patient not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': patient.to_dict()
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
    finally:
        db.close()

@app.route('/api/v2/patients', methods=['POST'])
def create_patient():
    """Create a new patient record in PostgreSQL"""
    data = request.get_json()
    
    # Validation
    required_fields = ['first_name', 'last_name', 'email', 'phone', 'date_of_birth']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    db = SessionLocal()
    try:
        # Create patient record
        patient = Patient(
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone=data['phone'],
            date_of_birth=data['date_of_birth'],
            address=data.get('address', ''),
            medical_history=data.get('medical_history', []),
            telemedicine_enabled=data.get('telemedicine_enabled', True)
        )
        
        db.add(patient)
        db.commit()
        db.refresh(patient)
        
        return jsonify({
            'success': True,
            'data': patient.to_dict(),
            'message': 'Patient created successfully'
        }), 201
    except Exception as e:
        db.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
    finally:
        db.close()

@app.route('/api/v2/patients/<int:patient_id>', methods=['PUT'])
def update_patient(patient_id):
    """Update patient information in PostgreSQL"""
    data = request.get_json()
    
    db = SessionLocal()
    try:
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            return jsonify({
                'success': False,
                'error': 'Patient not found'
            }), 404
        
        # Update fields
        updatable_fields = ['first_name', 'last_name', 'email', 'phone', 
                            'address', 'medical_history', 'telemedicine_enabled']
        for field in updatable_fields:
            if field in data:
                setattr(patient, field, data[field])
        
        patient.updated_at = datetime.now()
        db.commit()
        db.refresh(patient)
        
        return jsonify({
            'success': True,
            'data': patient.to_dict(),
            'message': 'Patient updated successfully'
        }), 200
    except Exception as e:
        db.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
    finally:
        db.close()

@app.route('/api/v2/patients/<int:patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    """Delete a patient record from PostgreSQL"""
    db = SessionLocal()
    try:
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            return jsonify({
                'success': False,
                'error': 'Patient not found'
            }), 404
        
        db.delete(patient)
        db.commit()
        
        return jsonify({
            'success': True,
            'message': 'Patient deleted successfully'
        }), 200
    except Exception as e:
        db.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
    finally:
        db.close()

@app.route('/api/v2/patients/<int:patient_id>/telemedicine', methods=['GET'])
def check_telemedicine_eligibility(patient_id):
    """Check if patient is eligible for telemedicine (NEW in v2.0)"""
    db = SessionLocal()
    try:
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            return jsonify({
                'success': False,
                'error': 'Patient not found'
            }), 404
        
        return jsonify({
            'success': True,
            'patient_id': patient_id,
            'telemedicine_enabled': patient.telemedicine_enabled,
            'email_verified': bool(patient.email),
            'eligible': patient.telemedicine_enabled and bool(patient.email)
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
    finally:
        db.close()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)
