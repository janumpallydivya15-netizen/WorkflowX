import time
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models import Incident, Workflow, WorkflowStep, WorkflowExecution, RecoveryPlan, RecoveryAttempt
from .execution_service import ExecutionService
from ..schemas.recovery import RecoveryPlanCreate, RecoveryStrategy

def generate_recovery_plan(db: Session, incident_id: int) -> RecoveryPlanCreate:
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    workflow = db.query(Workflow).filter(Workflow.id == incident.workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
        
    # Get execution context
    steps = db.query(WorkflowStep).filter(
        WorkflowStep.workflow_id == workflow.id,
        WorkflowStep.is_enabled == True
    ).order_by(WorkflowStep.step_order).all()
    
    prev_step = None
    next_step = None
    
    failed_index = -1
    for i, s in enumerate(steps):
        if s.name == incident.failed_step:
            failed_index = i
            break
            
    if failed_index != -1:
        if failed_index > 0:
            prev_step = steps[failed_index - 1].name
        if failed_index < len(steps) - 1:
            next_step = steps[failed_index + 1].name
            
    # Calculate retries using AutonomousRecoveryEngine
    current_retry_count = db.query(RecoveryAttempt).filter(
        RecoveryAttempt.incident_id == incident_id,
        RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
    ).count()
    
    from .settings_service import SettingsService
    from .recovery_engine import AutonomousRecoveryEngine
    
    config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
    effective_max_retries = config["max_retries"]
        
    from .incident_service import IncidentService
    f_type = IncidentService._classify_failure(incident.error_code)
    
    strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, config)
    
    strategy = RecoveryStrategy(strategy_data["strategy"])
    reason = strategy_data["reason"]
    confidence = strategy_data["confidence"]
    human_intervention_required = strategy_data["human_intervention_required"]
    retry_allowed = strategy_data["retry_allowed"]
    recommended_delay_seconds = strategy_data["recommended_delay"]
    max_retries = effective_max_retries
    remaining_retries = max(0, max_retries - current_retry_count)

    return RecoveryPlanCreate(
        incident_id=incident_id,
        strategy=strategy,
        reason=reason,
        confidence=confidence,
        retry_allowed=retry_allowed,
        current_retry_count=current_retry_count,
        max_retries=max_retries,
        remaining_retries=remaining_retries,
        recommended_delay_seconds=recommended_delay_seconds,
        human_intervention_required=human_intervention_required,
        failed_step=incident.failed_step,
        previous_step=prev_step,
        next_step=next_step,
        status="PROPOSED"
    )

def create_or_update_recovery_plan(db: Session, incident_id: int) -> RecoveryPlan:
    plan_data = generate_recovery_plan(db, incident_id)
    
    existing_plan = db.query(RecoveryPlan).filter(RecoveryPlan.incident_id == incident_id).first()
    
    if existing_plan:
        existing_plan.strategy = plan_data.strategy.value
        existing_plan.reason = plan_data.reason
        existing_plan.confidence = plan_data.confidence
        existing_plan.retry_allowed = plan_data.retry_allowed
        existing_plan.current_retry_count = plan_data.current_retry_count
        existing_plan.max_retries = plan_data.max_retries
        existing_plan.remaining_retries = plan_data.remaining_retries
        existing_plan.recommended_delay_seconds = plan_data.recommended_delay_seconds
        existing_plan.human_intervention_required = plan_data.human_intervention_required
        existing_plan.failed_step = plan_data.failed_step
        existing_plan.previous_step = plan_data.previous_step
        existing_plan.next_step = plan_data.next_step
        existing_plan.status = plan_data.status
    else:
        existing_plan = RecoveryPlan(**plan_data.dict())
        db.add(existing_plan)
        
    db.commit()
    db.refresh(existing_plan)
    return existing_plan

def get_recovery_plan(db: Session, incident_id: int) -> RecoveryPlan:
    return db.query(RecoveryPlan).filter(RecoveryPlan.incident_id == incident_id).first()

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
        started_at=datetime.utcnow(),
        reason=plan.reason,
        confidence=plan.confidence,
        retry_allowed=plan.retry_allowed,
        current_retry_count=plan.current_retry_count,
        max_retries=plan.max_retries,
        remaining_retries=plan.remaining_retries,
        recommended_delay_seconds=plan.recommended_delay_seconds
    )
    db.add(attempt)
    plan.status = "EXECUTING"
    incident.status = "RECOVERING"
    db.commit()
    db.refresh(attempt)
    
    try:
        strategy = RecoveryStrategy(plan.strategy)
        
        if strategy in [RecoveryStrategy.RETRY, RecoveryStrategy.RETRY_WITH_BACKOFF]:
            if not plan.retry_allowed or plan.remaining_retries <= 0:
                raise ValueError("Retries exhausted or not allowed for this plan")
            
            # Use recommended delay for backoff
            if strategy == RecoveryStrategy.RETRY_WITH_BACKOFF and plan.recommended_delay_seconds > 0:
                time.sleep(plan.recommended_delay_seconds)
                
            # Resume existing execution
            exec_id = incident.execution_id
            retry_exec = ExecutionService.resume_execution(db, exec_id, plan.failed_step)
            
            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after retry."
                
                current_retries = db.query(RecoveryAttempt).filter(
                    RecoveryAttempt.incident_id == incident.id,
                    RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
                ).count()
                plan.current_retry_count = current_retries
                
                from .recovery_engine import AutonomousRecoveryEngine
                config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
                plan.remaining_retries = max(0, config["max_retries"] - current_retries)
                
                plan.status = "EXECUTED"
                plan.human_intervention_required = False
                incident.status = "RECOVERED"
                incident.resolved_at = datetime.utcnow()
            else:
                attempt.status = "FAILED"
                attempt.error_code = "RETRY_FAILED"
                attempt.error_message = retry_exec.error_message
                attempt.result = "Recovery retry failed."
                
                # Update retry counters
                current_retries = db.query(RecoveryAttempt).filter(
                    RecoveryAttempt.incident_id == incident.id,
                    RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
                ).count()
                
                plan.current_retry_count = current_retries
                
                from .recovery_engine import AutonomousRecoveryEngine
                config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
                plan.remaining_retries = max(0, config["max_retries"] - current_retries)
                
                if plan.remaining_retries > 0:
                    plan.status = "PROPOSED"
                    incident.status = "OPEN"
                else:
                    plan.status = "FAILED"
                    plan.human_intervention_required = True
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
                    incident.resolved_at = datetime.utcnow()
                    plan.human_intervention_required = False
                else:
                    attempt.status = "FAILED"
                    attempt.result = "Execution failed after skipping step."
                    plan.status = "FAILED"
                    incident.status = "OPEN"
            else:
                incident.status = "RECOVERED"
                incident.resolved_at = datetime.utcnow()
                plan.human_intervention_required = False
                
        elif strategy == RecoveryStrategy.RESTART_WORKFLOW:
            # Re-execute entire workflow
            retry_exec = ExecutionService.execute_workflow(db, workflow.id)
            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after restarting workflow."
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
                incident.resolved_at = datetime.utcnow()
                plan.human_intervention_required = False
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
            "reason": attempt.reason if attempt.reason is not None else (plan.reason if plan else ""),
            "confidence": attempt.confidence if attempt.confidence is not None else (plan.confidence if plan else 0.0),
            "retry_allowed": attempt.retry_allowed if attempt.retry_allowed is not None else (plan.retry_allowed if plan else False),
            "current_retry_count": attempt.current_retry_count if attempt.current_retry_count is not None else (plan.current_retry_count if plan else 0),
            "max_retries": attempt.max_retries if attempt.max_retries is not None else (plan.max_retries if plan else 0),
            "remaining_retries": attempt.remaining_retries if attempt.remaining_retries is not None else (plan.remaining_retries if plan else 0),
            "recommended_delay_seconds": attempt.recommended_delay_seconds if attempt.recommended_delay_seconds is not None else (plan.recommended_delay_seconds if plan else 0),
            "plan_status": plan.status if plan else ""
        })
        
    return results
