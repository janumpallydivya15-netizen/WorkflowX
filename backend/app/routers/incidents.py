from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas.incident import IncidentResponse, IncidentIntelligenceResponse
from ..services.incident_service import IncidentService

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "module": "incidents"
    }

@router.get("", response_model=List[IncidentResponse])
def list_incidents(db: Session = Depends(get_db)):
    return IncidentService.get_incidents(db)

@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    return IncidentService.get_incident(db, incident_id)

@router.post("/analyze/{execution_id}", response_model=IncidentIntelligenceResponse)
def analyze_execution_failure(execution_id: int, db: Session = Depends(get_db)):
    return IncidentService.analyze_execution_failure(db, execution_id)


@router.get("/{incident_id}/timeline")
def get_incident_timeline(incident_id: int, db: Session = Depends(get_db)):
    from ..services.audit_service import AuditService
    return AuditService.get_events(db, incident_id=incident_id)
