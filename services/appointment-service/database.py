"""
Database configuration and models for Appointment Service
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
from datetime import datetime
import os

# Database URL from environment variable or default
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://healthcare:healthcare123@postgres:5432/healthcare_db')

# Create engine
engine = create_engine(DATABASE_URL, pool_pre_ping=True, echo=False)

# Create session
SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))

# Base class for models
Base = declarative_base()

class Appointment(Base):
    """Appointment model"""
    __tablename__ = 'appointments'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, nullable=False, index=True)
    doctor_id = Column(Integer, nullable=False, index=True)
    appointment_time = Column(String(50), nullable=False)
    duration = Column(Integer, default=30)
    type = Column(String(50), default='in-person')
    reason = Column(String(500))
    status = Column(String(50), default='scheduled', index=True)
    notes = Column(String(1000))
    telemedicine_link = Column(String(500))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'doctor_id': self.doctor_id,
            'appointment_time': self.appointment_time,
            'duration': self.duration,
            'type': self.type,
            'reason': self.reason,
            'status': self.status,
            'notes': self.notes,
            'telemedicine_link': self.telemedicine_link,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

def init_db():
    """Initialize database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
