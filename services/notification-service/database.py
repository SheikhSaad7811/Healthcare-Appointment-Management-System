"""
Database configuration and models for Notification Service
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON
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

class Notification(Base):
    """Notification model"""
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)
    channel = Column(String(50), nullable=False, index=True)
    type = Column(String(100), nullable=False)
    recipient = Column(String(255), nullable=False)
    subject = Column(String(500))
    message = Column(String(2000), nullable=False)
    status = Column(String(50), default='pending', index=True)
    delivery_result = Column(JSON)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now, index=True)
    delivered_at = Column(DateTime)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'channel': self.channel,
            'type': self.type,
            'recipient': self.recipient,
            'subject': self.subject,
            'message': self.message,
            'status': self.status,
            'delivery_result': self.delivery_result,
            'retry_count': self.retry_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None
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
