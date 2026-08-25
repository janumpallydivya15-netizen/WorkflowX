from sqlalchemy.orm import Session
from ..models.notification import Notification
from ..models import Workflow, Incident
from .audit_service import AuditEvent

class NotificationService:
    @staticmethod
    def check_and_create_notification(db: Session, event: AuditEvent):
        TARGET_EVENTS = {
            "RECOVERY_SUCCEEDED": "RECOVERY_SUCCESS",
            "RECOVERY_FAILED": "RECOVERY_FAILED",
            "RETRY_LIMIT_REACHED": "RETRY_LIMIT_REACHED",
            "INCIDENT_ESCALATED": "INCIDENT_ESCALATED",
            "HUMAN_INTERVENTION_REQUIRED": "HUMAN_INTERVENTION_REQUIRED"
        }
        
        if event.event_type not in TARGET_EVENTS:
            return
            
        try:
            workflow = None
            if event.workflow_id:
                workflow = db.query(Workflow).filter(Workflow.id == event.workflow_id).first()
                
            incident = None
            if event.incident_id:
                incident = db.query(Incident).filter(Incident.id == event.incident_id).first()
                
            severity = "INFO"
            if event.event_type in ["RECOVERY_FAILED", "RETRY_LIMIT_REACHED", "INCIDENT_ESCALATED", "HUMAN_INTERVENTION_REQUIRED"]:
                severity = "HIGH"
                
            notif_type = TARGET_EVENTS[event.event_type]
            
            wf_name = workflow.name if workflow else "Unknown Workflow"
            message = event.message
            
            if notif_type == "RECOVERY_SUCCESS":
                message = f"Incident #{event.incident_id} recovered successfully after retry on '{wf_name}'."
            elif notif_type == "RECOVERY_FAILED":
                message = f"Recovery failed for Incident #{event.incident_id} on '{wf_name}'."
            elif notif_type == "RETRY_LIMIT_REACHED":
                message = f"Maximum retries reached for Incident #{event.incident_id}. Escalation required."
            elif notif_type == "INCIDENT_ESCALATED":
                message = f"Incident #{event.incident_id} escalated on '{wf_name}'. Human intervention is required."
            elif notif_type == "HUMAN_INTERVENTION_REQUIRED":
                message = f"Automated recovery cannot continue for Incident #{event.incident_id}. Human intervention required."
            
            notification = Notification(
                event_type=notif_type,
                incident_id=event.incident_id,
                workflow_id=event.workflow_id,
                severity=severity,
                message=message,
                timestamp=event.timestamp
            )
            db.add(notification)
            db.commit()
        except Exception as e:
            # Must be non-blocking. Do not crash recovery.
            db.rollback()

    @staticmethod
    def get_notifications(db: Session, unread_only: bool = False):
        query = db.query(Notification).order_by(Notification.timestamp.desc())
        if unread_only:
            query = query.filter(Notification.is_read == False)
        notifs = query.all()
        
        results = []
        for n in notifs:
            wf_name = "Unknown"
            if n.workflow:
                wf_name = n.workflow.name
            results.append({
                "id": n.id,
                "timestamp": n.timestamp,
                "event_type": n.event_type,
                "incident_id": n.incident_id,
                "workflow_id": n.workflow_id,
                "workflow_name": wf_name,
                "severity": n.severity,
                "message": n.message,
                "is_read": n.is_read
            })
        return results

    @staticmethod
    def get_unread_count(db: Session):
        return db.query(Notification).filter(Notification.is_read == False).count()

    @staticmethod
    def mark_as_read(db: Session, notification_id: int):
        notif = db.query(Notification).filter(Notification.id == notification_id).first()
        if notif:
            notif.is_read = True
            db.commit()
        return {"success": True}

    @staticmethod
    def mark_all_as_read(db: Session):
        db.query(Notification).filter(Notification.is_read == False).update({"is_read": True})
        db.commit()
        return {"success": True}
