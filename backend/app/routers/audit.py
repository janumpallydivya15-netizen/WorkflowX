from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..services.audit_service import AuditService

router = APIRouter()

@router.get("")
def get_audit_events(
    db: Session = Depends(get_db),
    incident_id: int = Query(None),
    workflow_id: int = Query(None),
    event_type: str = Query(None)
):
    return AuditService.get_events(db, incident_id, workflow_id, event_type)
