from sqlalchemy.orm import Session
from ..models import AuditEvent
import json

class AuditService:
    @staticmethod
    def log_event(
        db: Session,
        event_type: str,
        message: str,
        incident_id: int = None,
        workflow_id: int = None,
        execution_id: int = None,
        metadata: dict = None
    ):
        event = AuditEvent(
            event_type=event_type,
            message=message,
            incident_id=incident_id,
            workflow_id=workflow_id,
            execution_id=execution_id,
            metadata_json=json.dumps(metadata) if metadata else None
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        
        # Fire non-blocking notification check
        try:
            from .notification_service import NotificationService
            NotificationService.check_and_create_notification(db, event)
        except Exception:
            pass
            
        return event

    @staticmethod
    def get_events(db: Session, incident_id: int = None, workflow_id: int = None, event_type: str = None):
        query = db.query(AuditEvent)
        if incident_id is not None:
            query = query.filter(AuditEvent.incident_id == incident_id)
        if workflow_id is not None:
            query = query.filter(AuditEvent.workflow_id == workflow_id)
        if event_type:
            query = query.filter(AuditEvent.event_type == event_type)
            
        return query.order_by(AuditEvent.timestamp.desc()).all()
