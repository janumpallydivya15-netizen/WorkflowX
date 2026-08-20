import re

with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

new_func = """
def get_all_recovery_history(db: Session):
    from sqlalchemy.orm import joinedload
    from ..models import RecoveryAttempt, RecoveryPlan, Incident, Workflow
    
    attempts = db.query(RecoveryAttempt).order_by(RecoveryAttempt.created_at.desc()).all()
    results = []
    
    for attempt in attempts:
        incident = db.query(Incident).filter(Incident.id == attempt.incident_id).first()
        plan = db.query(RecoveryPlan).filter(RecoveryPlan.id == attempt.recovery_plan_id).first()
        workflow = None
        if incident:
            workflow = db.query(Workflow).filter(Workflow.id == incident.workflow_id).first()
            
        results.append({
            "id": attempt.id,
            "incident_id": attempt.incident_id,
            "workflow_name": workflow.name if workflow else "Unknown",
            "failed_step": plan.failed_step if plan else "Unknown",
            "strategy": attempt.strategy,
            "attempt_number": attempt.attempt_number,
            "status": attempt.status,
            "started_at": attempt.started_at,
            "completed_at": attempt.completed_at,
            "result": attempt.result,
            "error_code": attempt.error_code,
            "error_message": attempt.error_message,
            
            # Detail fields
            "failure_type": incident.error_code if incident else "Unknown",
            "original_error": incident.error_message if incident else "Unknown",
            "reason": plan.reason if plan else "",
            "confidence": plan.confidence if plan else 0.0,
            "retry_allowed": plan.retry_allowed if plan else False,
            "current_retry_count": plan.current_retry_count if plan else 0,
            "max_retries": plan.max_retries if plan else 0,
            "remaining_retries": plan.remaining_retries if plan else 0,
            "plan_status": plan.status if plan else ""
        })
        
    return results
"""

if "def get_all_recovery_history" not in content:
    content += "\n" + new_func
    with open('backend/app/services/recovery_service.py', 'w') as f:
        f.write(content)
    print("Added get_all_recovery_history")
else:
    print("Function already exists")
