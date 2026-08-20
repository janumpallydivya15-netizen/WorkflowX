import re

with open('backend/app/services/dashboard_service.py', 'r') as f:
    content = f.read()

# Add logic for MTTR, average duration, escalated incidents, workflow reliability

new_content = """from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models import Workflow, WorkflowExecution, Incident, RecoveryAttempt, RecoveryPlan
import datetime

def get_dashboard_summary(db: Session):
    # Workflows
    total_workflows = db.query(Workflow).count()
    active_workflows = db.query(Workflow).filter(Workflow.status == 'ACTIVE').count()
    
    # Executions
    total_executions = db.query(WorkflowExecution).count()
    success_executions = db.query(WorkflowExecution).filter(WorkflowExecution.status == 'SUCCESS').count()
    failed_executions = db.query(WorkflowExecution).filter(WorkflowExecution.status == 'FAILED').count()
    
    # Incidents
    total_incidents = db.query(Incident).count()
    open_incidents = db.query(Incident).filter(Incident.status == 'OPEN').count()
    analyzing_incidents = db.query(Incident).filter(Incident.status == 'ANALYZING').count()
    recovering_incidents = db.query(Incident).filter(Incident.status == 'RECOVERING').count()
    recovered_incidents = db.query(Incident).filter(Incident.status == 'RECOVERED').count()
    escalated_incidents = db.query(Incident).filter(Incident.status == 'ESCALATED').count()
    closed_incidents = db.query(Incident).filter(Incident.status == 'CLOSED').count()
    
    # Incident Failure Types
    failure_types = db.query(Incident.error_code, func.count(Incident.id)).group_by(Incident.error_code).all()
    failure_type_breakdown = {code: count for code, count in failure_types}
    most_common_failure = "N/A"
    if failure_type_breakdown:
        most_common_failure = max(failure_type_breakdown.items(), key=lambda x: x[1])[0]
        
    # Incident Resolution Time & MTTR
    recovered_incs = db.query(Incident).filter(Incident.status == 'RECOVERED', Incident.resolved_at.isnot(None)).all()
    mttr_seconds = 0
    if recovered_incs:
        total_time = sum((inc.resolved_at - inc.created_at).total_seconds() for inc in recovered_incs)
        mttr_seconds = total_time / len(recovered_incs)
    
    # Recovery
    total_recovery_attempts = db.query(RecoveryAttempt).count()
    success_recovery_attempts = db.query(RecoveryAttempt).filter(RecoveryAttempt.status == 'SUCCESS').count()
    failed_recovery_attempts = db.query(RecoveryAttempt).filter(RecoveryAttempt.status == 'FAILED').count()
    
    recovery_strategies = db.query(RecoveryAttempt.strategy, func.count(RecoveryAttempt.id)).group_by(RecoveryAttempt.strategy).all()
    strategy_breakdown = {strategy: count for strategy, count in recovery_strategies}
    
    success_rate = 0.0
    if total_recovery_attempts > 0:
        success_rate = (success_recovery_attempts / total_recovery_attempts) * 100.0
        
    all_attempts = db.query(RecoveryAttempt).filter(RecoveryAttempt.completed_at.isnot(None)).all()
    avg_recovery_duration = 0
    if all_attempts:
        total_duration = sum((att.completed_at - att.started_at).total_seconds() for att in all_attempts if att.started_at)
        avg_recovery_duration = total_duration / len(all_attempts)
        
    # Workflow Health
    workflows = db.query(Workflow).all()
    workflow_health = []
    most_failure_prone = "N/A"
    max_fails = -1
    
    for wf in workflows:
        wf_executions = db.query(WorkflowExecution).filter(WorkflowExecution.workflow_id == wf.id).count()
        wf_success = db.query(WorkflowExecution).filter(WorkflowExecution.workflow_id == wf.id, WorkflowExecution.status == 'SUCCESS').count()
        wf_failed = db.query(WorkflowExecution).filter(WorkflowExecution.workflow_id == wf.id, WorkflowExecution.status == 'FAILED').count()
        wf_open_incidents = db.query(Incident).filter(Incident.workflow_id == wf.id, Incident.status.in_(['OPEN', 'ANALYZING', 'RECOVERING'])).count()
        wf_recovered = db.query(Incident).filter(Incident.workflow_id == wf.id, Incident.status == 'RECOVERED').count()
        wf_escalated = db.query(Incident).filter(Incident.workflow_id == wf.id, Incident.status == 'ESCALATED').count()
        
        wf_success_rate = 0.0
        if wf_executions > 0:
            wf_success_rate = (wf_success / wf_executions) * 100.0
            
        if wf_failed > max_fails:
            max_fails = wf_failed
            most_failure_prone = wf.name
            
        # wf_mttr
        wf_recs = [inc for inc in recovered_incs if inc.workflow_id == wf.id]
        wf_mttr = 0
        if wf_recs:
            wf_mttr = sum((inc.resolved_at - inc.created_at).total_seconds() for inc in wf_recs) / len(wf_recs)
            
        workflow_health.append({
            "id": wf.id,
            "name": wf.name,
            "status": wf.status,
            "criticality": wf.criticality,
            "total_executions": wf_executions,
            "success_executions": wf_success,
            "failed_executions": wf_failed,
            "success_rate": wf_success_rate,
            "open_incidents": wf_open_incidents,
            "recovered_incidents": wf_recovered,
            "escalated_incidents": wf_escalated,
            "average_recovery_time": wf_mttr
        })
        
    return {
        "workflows": {
            "total": total_workflows,
            "active": active_workflows,
            "most_failure_prone": most_failure_prone if max_fails > 0 else "N/A"
        },
        "executions": {
            "total": total_executions,
            "success": success_executions,
            "failed": failed_executions
        },
        "incidents": {
            "total": total_incidents,
            "open": open_incidents,
            "analyzing": analyzing_incidents,
            "recovering": recovering_incidents,
            "recovered": recovered_incidents,
            "escalated": escalated_incidents,
            "closed": closed_incidents,
            "failure_types": failure_type_breakdown,
            "most_common_failure": most_common_failure,
            "mttr": mttr_seconds
        },
        "recovery": {
            "total": total_recovery_attempts,
            "success": success_recovery_attempts,
            "failed": failed_recovery_attempts,
            "success_rate": success_rate,
            "strategies": strategy_breakdown,
            "average_duration": avg_recovery_duration
        },
        "workflow_health": workflow_health
    }

def get_recent_activity(db: Session):
    activity = []
    
    # Get last 10 executions
    executions = db.query(WorkflowExecution).order_by(WorkflowExecution.started_at.desc()).limit(10).all()
    for ex in executions:
        wf = db.query(Workflow).filter(Workflow.id == ex.workflow_id).first()
        activity.append({
            "type": "Execution",
            "workflow": wf.name if wf else "Unknown",
            "status": ex.status,
            "timestamp": ex.started_at,
            "description": f"Execution {ex.status}"
        })
        
    # Get last 10 incidents
    incidents = db.query(Incident).order_by(Incident.created_at.desc()).limit(10).all()
    for inc in incidents:
        wf = db.query(Workflow).filter(Workflow.id == inc.workflow_id).first()
        activity.append({
            "type": "Incident",
            "workflow": wf.name if wf else "Unknown",
            "status": inc.status,
            "timestamp": inc.created_at,
            "description": f"Incident {inc.status} - {inc.error_message}"
        })
        
    # Get last 10 recovery attempts
    attempts = db.query(RecoveryAttempt).order_by(RecoveryAttempt.created_at.desc()).limit(10).all()
    for att in attempts:
        inc = db.query(Incident).filter(Incident.id == att.incident_id).first()
        wf = None
        if inc:
            wf = db.query(Workflow).filter(Workflow.id == inc.workflow_id).first()
            
        activity.append({
            "type": "Recovery",
            "workflow": wf.name if wf else "Unknown",
            "status": att.status,
            "timestamp": att.created_at,
            "description": f"Recovery {att.status} via {att.strategy}"
        })
        
    # Sort all activity by timestamp desc and take top 15
    activity.sort(key=lambda x: x["timestamp"] if x["timestamp"] else datetime.datetime.min, reverse=True)
    return activity[:15]
"""

with open('backend/app/services/dashboard_service.py', 'w') as f:
    f.write(new_content)
print("Successfully patched dashboard_service.py")
