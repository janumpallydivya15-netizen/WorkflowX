import json
import time
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models import Incident, Workflow, WorkflowStep, WorkflowExecution, RecoveryPlan, RecoveryAttempt
from ..schemas.recovery import RecoveryPlanCreate, RecoveryStrategy
from .execution_service import ExecutionService
from .incident_service import IncidentService

def execute_recovery_plan(db: Session, plan_id: int) -> RecoveryAttempt:
    plan = db.query(RecoveryPlan).filter(RecoveryPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Recovery plan not found")
        
    incident = db.query(Incident).filter(Incident.id == plan.incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    workflow = db.query(Workflow).filter(Workflow.id == incident.workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
        
    if workflow.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Workflow is not active")
        
    if plan.status not in ["PROPOSED", "APPROVED"]:
        raise HTTPException(status_code=400, detail="Recovery plan has already been executed.")
        
    # Check if a recovery attempt is already running
    running_attempt = db.query(RecoveryAttempt).filter(
        RecoveryAttempt.recovery_plan_id == plan.id,
        RecoveryAttempt.status == "RUNNING"
    ).first()
    if running_attempt:
        raise HTTPException(status_code=400, detail="Recovery is already in progress.")

    # Calculate attempt number
    attempt_number = db.query(RecoveryAttempt).filter(
        RecoveryAttempt.incident_id == incident.id
    ).count() + 1
    
    attempt = RecoveryAttempt(
        recovery_plan_id=plan.id,
        incident_id=incident.id,
        strategy=plan.strategy,
        attempt_number=attempt_number,
        status="RUNNING",
        started_at=datetime.utcnow()
    )
    db.add(attempt)
    plan.status = "EXECUTING"
    db.commit()
    db.refresh(attempt)
    
    try:
        strategy = RecoveryStrategy(plan.strategy)
        
        if strategy in [RecoveryStrategy.RETRY, RecoveryStrategy.RETRY_WITH_BACKOFF]:
            if not plan.retry_allowed or plan.remaining_retries <= 0:
                raise ValueError("Retries exhausted or not allowed for this plan")
            
            # Use recommended delay for backoff
            if strategy == RecoveryStrategy.RETRY_WITH_BACKOFF and plan.recommended_delay_seconds > 0:
                time.sleep(min(plan.recommended_delay_seconds, 10))  # Cap for test safety
                
            # Resume existing execution
            exec_id = incident.execution_id
            retry_exec = ExecutionService.resume_execution(db, exec_id, plan.failed_step)
            
            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after retry."
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
            else:
                attempt.status = "FAILED"
                attempt.error_code = "RETRY_FAILED"
                attempt.error_message = retry_exec.error_message
                attempt.result = "Recovery retry failed."
                plan.status = "FAILED"
                
                # If retries exhausted after this attempt, escalate
                current_retries = db.query(RecoveryAttempt).filter(
                    RecoveryAttempt.incident_id == incident.id,
                    RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
                ).count()
                
                if current_retries >= workflow.max_retries:
                    incident.status = "ESCALATED"
                
        elif strategy == RecoveryStrategy.ESCALATE:
            attempt.status = "ESCALATED"
            attempt.result = "Recovery execution escalated the incident because automated recovery is not safe or retries are exhausted."
            plan.status = "EXECUTED"
            incident.status = "ESCALATED"
            
        elif strategy == RecoveryStrategy.NO_ACTION:
            attempt.status = "SKIPPED"
            attempt.result = "No automated recovery action is appropriate for this failure."
            plan.status = "EXECUTED"
            incident.status = "OPEN"
            
        elif strategy == RecoveryStrategy.SKIP_STEP:
            # Skipping logic
            if workflow.criticality in ["CRITICAL", "HIGH"]:
                raise ValueError("Cannot automatically skip step for CRITICAL or HIGH workflow")
                
            attempt.status = "SUCCESS"
            attempt.result = f"Step {plan.failed_step} was skipped as part of the recovery plan."
            plan.status = "EXECUTED"
            
            if plan.next_step:
                retry_exec = ExecutionService.resume_execution(db, incident.execution_id, plan.next_step)
                if retry_exec.status == "SUCCESS":
                    incident.status = "RECOVERED"
                else:
                    attempt.status = "FAILED"
                    attempt.result = "Execution failed after skipping step."
                    plan.status = "FAILED"
                    incident.status = "OPEN"
            else:
                incident.status = "RECOVERED"
                
        elif strategy == RecoveryStrategy.RESTART_WORKFLOW:
            # Re-execute entire workflow
            retry_exec = ExecutionService.execute_workflow(db, workflow.id)
            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after restarting workflow."
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
            else:
                attempt.status = "FAILED"
                attempt.error_code = "RESTART_FAILED"
                attempt.error_message = retry_exec.error_message
                attempt.result = "Workflow restart failed."
                plan.status = "FAILED"
                
    except Exception as e:
        attempt.status = "FAILED"
        attempt.error_code = "EXECUTION_ERROR"
        attempt.error_message = str(e)
        attempt.result = "Recovery execution encountered an error."
        plan.status = "FAILED"

    attempt.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(attempt)
    return attempt

def get_recovery_attempts(db: Session, incident_id: int):
    return db.query(RecoveryAttempt).filter(
        RecoveryAttempt.incident_id == incident_id
    ).order_by(RecoveryAttempt.created_at.desc()).all()
