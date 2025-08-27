from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
from datetime import datetime, timedelta

from models import (
    get_session, ThreatIncident, Alert, ThreatIncidentResponse, 
    AlertResponse, ThreatAnalysis
)
from config import Config

app = FastAPI(
    title="Threat Intelligence API",
    description="API for monitoring and analyzing data leaks and security threats",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Templates for web interface
templates = Jinja2Templates(directory="templates")

# API Routes
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Main dashboard page"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/api/threats", response_model=List[ThreatIncidentResponse])
async def get_threats(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    threat_type: Optional[str] = None,
    severity: Optional[str] = None,
    source: Optional[str] = None,
    db: Session = Depends(get_session)
):
    """Get threat incidents with optional filtering"""
    query = db.query(ThreatIncident)
    
    if threat_type:
        query = query.filter(ThreatIncident.threat_type == threat_type)
    
    if severity:
        query = query.filter(ThreatIncident.severity == severity)
    
    if source:
        query = query.filter(ThreatIncident.source.contains(source))
    
    threats = query.order_by(ThreatIncident.created_at.desc()).offset(skip).limit(limit).all()
    return threats

@app.get("/api/threats/{threat_id}", response_model=ThreatIncidentResponse)
async def get_threat(threat_id: int, db: Session = Depends(get_session)):
    """Get a specific threat incident by ID"""
    threat = db.query(ThreatIncident).filter(ThreatIncident.id == threat_id).first()
    if not threat:
        raise HTTPException(status_code=404, detail="Threat incident not found")
    return threat

@app.get("/api/threats/analysis/summary", response_model=ThreatAnalysis)
async def get_threat_analysis(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_session)
):
    """Get threat analysis summary"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    # Get threats in date range
    threats = db.query(ThreatIncident).filter(
        ThreatIncident.created_at >= cutoff_date
    ).all()
    
    # Calculate statistics
    total_incidents = len(threats)
    
    # Incidents by type
    incidents_by_type = {}
    for threat in threats:
        incidents_by_type[threat.threat_type] = incidents_by_type.get(threat.threat_type, 0) + 1
    
    # Incidents by severity
    incidents_by_severity = {}
    for threat in threats:
        incidents_by_severity[threat.severity] = incidents_by_severity.get(threat.severity, 0) + 1
    
    # Recent incidents
    recent_incidents = db.query(ThreatIncident).order_by(
        ThreatIncident.created_at.desc()
    ).limit(10).all()
    
    # Top sources
    top_sources = db.query(ThreatIncident.source).group_by(
        ThreatIncident.source
    ).count()
    
    # Threat trends (daily counts)
    threat_trends = []
    for i in range(days):
        date = cutoff_date + timedelta(days=i)
        count = db.query(ThreatIncident).filter(
            ThreatIncident.created_at >= date,
            ThreatIncident.created_at < date + timedelta(days=1)
        ).count()
        threat_trends.append({
            "date": date.strftime("%Y-%m-%d"),
            "count": count
        })
    
    return ThreatAnalysis(
        total_incidents=total_incidents,
        incidents_by_type=incidents_by_type,
        incidents_by_severity=incidents_by_severity,
        recent_incidents=recent_incidents,
        top_sources=[{"source": "Total Sources", "count": top_sources}],
        threat_trends=threat_trends
    )

@app.get("/api/alerts", response_model=List[AlertResponse])
async def get_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    sent: Optional[bool] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_session)
):
    """Get alerts with optional filtering"""
    query = db.query(Alert)
    
    if sent is not None:
        query = query.filter(Alert.sent == sent)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
    return alerts

@app.get("/api/alerts/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: int, db: Session = Depends(get_session)):
    """Get a specific alert by ID"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert

@app.post("/api/alerts/{alert_id}/resend")
async def resend_alert(alert_id: int, db: Session = Depends(get_session)):
    """Resend a specific alert"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    # Reset alert status
    alert.sent = False
    alert.sent_at = None
    db.commit()
    
    return {"message": "Alert marked for resending", "alert_id": alert_id}

@app.get("/api/sources")
async def get_monitoring_sources():
    """Get list of monitoring sources"""
    return {
        "sources": Config.MONITORING_SOURCES,
        "keywords": Config.MONITORING_KEYWORDS,
        "categories": list(Config.THREAT_CATEGORIES.keys())
    }

@app.get("/api/stats")
async def get_system_stats(db: Session = Depends(get_session)):
    """Get system statistics"""
    total_threats = db.query(ThreatIncident).count()
    total_alerts = db.query(Alert).count()
    pending_alerts = db.query(Alert).filter(Alert.sent == False).count()
    
    # Recent activity
    recent_threats = db.query(ThreatIncident).filter(
        ThreatIncident.created_at >= datetime.utcnow() - timedelta(hours=24)
    ).count()
    
    recent_alerts = db.query(Alert).filter(
        Alert.created_at >= datetime.utcnow() - timedelta(hours=24)
    ).count()
    
    return {
        "total_threats": total_threats,
        "total_alerts": total_alerts,
        "pending_alerts": pending_alerts,
        "recent_threats_24h": recent_threats,
        "recent_alerts_24h": recent_alerts,
        "uptime": "running",
        "last_update": datetime.utcnow().isoformat()
    }

# Web Interface Routes
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard page"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/threats", response_class=HTMLResponse)
async def threats_page(request: Request):
    """Threats listing page"""
    return templates.TemplateResponse("threats.html", {"request": request})

@app.get("/alerts", response_class=HTMLResponse)
async def alerts_page(request: Request):
    """Alerts page"""
    return templates.TemplateResponse("alerts.html", {"request": request})

@app.get("/analysis", response_class=HTMLResponse)
async def analysis_page(request: Request):
    """Analysis and reporting page"""
    return templates.TemplateResponse("analysis.html", {"request": request})

if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=Config.DEBUG
    )
