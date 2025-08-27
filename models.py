from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from config import Config

Base = declarative_base()

# SQLAlchemy Models
class ThreatIncident(Base):
    __tablename__ = "threat_incidents"
    
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    author = Column(String(200))
    detection_date = Column(DateTime, default=datetime.utcnow)
    threat_type = Column(String(100), nullable=False)
    severity = Column(String(50))
    views = Column(Integer, default=0)
    size = Column(String(100))
    metadata = Column(JSON)
    processed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, nullable=False)
    alert_type = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String(50), nullable=False)
    sent = Column(Boolean, default=False)
    sent_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

class MonitoringSource(Base):
    __tablename__ = "monitoring_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(500), unique=True, nullable=False)
    name = Column(String(200))
    active = Column(Boolean, default=True)
    last_check = Column(DateTime)
    success_rate = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

# Pydantic Models for API
class ThreatIncidentCreate(BaseModel):
    source: str
    content: str
    author: Optional[str] = None
    detection_date: Optional[datetime] = None
    threat_type: str
    severity: Optional[str] = None
    views: Optional[int] = 0
    size: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ThreatIncidentResponse(BaseModel):
    id: int
    source: str
    content: str
    author: Optional[str]
    detection_date: datetime
    threat_type: str
    severity: Optional[str]
    views: int
    size: Optional[str]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True

class AlertCreate(BaseModel):
    incident_id: int
    alert_type: str
    message: str
    severity: str

class AlertResponse(BaseModel):
    id: int
    incident_id: int
    alert_type: str
    message: str
    severity: str
    sent: bool
    sent_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ThreatAnalysis(BaseModel):
    total_incidents: int
    incidents_by_type: Dict[str, int]
    incidents_by_severity: Dict[str, int]
    recent_incidents: List[ThreatIncidentResponse]
    top_sources: List[Dict[str, Any]]
    threat_trends: List[Dict[str, Any]]

# Database connection
def get_database():
    engine = create_engine(Config.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    return engine

def get_session():
    engine = get_database()
    return Session(engine)
