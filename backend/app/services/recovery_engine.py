from .audit_service import AuditService
from .settings_service import SettingsService

from sqlalchemy.orm import Session
from datetime import datetime
import time

from ..models import WorkflowExecution, Incident, RecoveryPlan, RecoveryAttempt, Workflow
from .incident_service import IncidentService
from .recovery_service import create_or_update_recovery_plan, execute_recovery_plan, get_recovery_attempts

class AutonomousRecoveryEngine:
    
    @staticmethod
    def _classify_error(error_code: str) -> str:
        code = error_code.upper().strip()
        if code in ["API_500", "API_502", "API_503", "API_504", "API_FAILURE"]:
            return "API_FAILURE"
        elif code in ["TIMEOUT", "STEP_TIMEOUT"]:
            return "TIMEOUT"
        elif code in ["AUTH_401", "AUTH_403", "UNAUTHORIZED", "FORBIDDEN"]:
            return "AUTHENTICATION_FAILURE"
        elif code in ["DEPENDENCY_UNAVAILABLE", "CONNECTION_REFUSED", "DB_CONNECTION_ERROR", "DATABASE_ERROR", "DEPENDENCY_FAILURE"]:
            return "DEPENDENCY_FAILURE"
        elif code in ["CONFIG_ERROR", "INVALID_CONFIGURATION", "MISSING_CONFIGURATION", "CONFIGURATION_FAILURE"]:
            return "CONFIGURATION_FAILURE"
        else:
            return "UNKNOWN_FAILURE"

    @staticmethod
    @staticmethod
    def get_effective_config(db, workflow_id: int):
        from .settings_service import SettingsService
        from ..models import Workflow
        settings = SettingsService.get_settings(db)
        workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        
        auto_recovery = settings.auto_recovery_enabled
        if workflow and workflow.auto_recovery_enabled is not None:
            auto_recovery = workflow.auto_recovery_enabled
            
        effective_max_retries = workflow.max_retries if workflow and workflow.max_retries is not None else settings.max_retries
        if not settings.retry_enabled:
            effective_max_retries = 0
            
        return {
            "auto_recovery_enabled": auto_recovery,
            "retry_enabled": settings.retry_enabled,
            "max_retries": effective_max_retries,
            "initial_delay_seconds": settings.initial_delay_seconds,
            "max_backoff_delay_seconds": settings.max_backoff_delay_seconds,
            "backoff_strategy": settings.backoff_strategy,
            "workflow": workflow
        }

    @staticmethod
    def _select_strategy(failure_type: str, retry_count: int, config: dict):

        retryable_types = ["API_FAILURE", "TIMEOUT", "DEPENDENCY_FAILURE"]
        escalate_types = ["AUTHENTICATION_FAILURE", "CONFIGURATION_FAILURE", "UNKNOWN_FAILURE"]
        
        auto_recovery = config["auto_recovery_enabled"]
        workflow = config["workflow"]
        max_retries = config["max_retries"]
        
        if not auto_recovery:
            reason = "Automatic recovery is globally disabled." if (not workflow or workflow.auto_recovery_enabled is None) else "Automatic recovery is disabled for this workflow."
            return {
                "strategy": "ESCALATE",
                "reason": reason,
                "confidence": 1.0,
                "retry_allowed": False,
                "recommended_delay": 0,
                "human_intervention_required": True
            }

        if failure_type in escalate_types:
            return {
                "strategy": "ESCALATE",
                "reason": "Failure type is not automatically recoverable.",
                "confidence": 0.95,
                "retry_allowed": False,
                "recommended_delay": 0,
                "human_intervention_required": True
            }
            
        if failure_type in retryable_types:
            if retry_count >= max_retries:
                return {
                    "strategy": "ESCALATE",
                    "reason": "External API failure persisted after maximum retry attempts.",
                    "confidence": 0.95,
                    "retry_allowed": False,
                    "recommended_delay": 0,
                    "human_intervention_required": True
                }
            else:
                base_delay = config["initial_delay_seconds"]
                delay = base_delay * (2 ** retry_count)
                if delay > config["max_backoff_delay_seconds"]:
                    delay = config["max_backoff_delay_seconds"]
                
                return {
                    "strategy": "RETRY_WITH_BACKOFF",
                    "reason": "External API failure may be temporary.",
                    "confidence": 0.90,
                    "retry_allowed": True,
                    "recommended_delay": delay,
                    "human_intervention_required": False
                }
                
        # Fallback
        return {
            "strategy": "ESCALATE",
            "reason": "Failure type could not be confidently matched.",
            "confidence": 0.50,
            "retry_allowed": False,
            "recommended_delay": 0,
            "human_intervention_required": True
        }

    @staticmethod
    def process_failure_async(db: Session, execution_id: int):
        """
        Processes a workflow execution failure autonomously.
        This includes creating the incident, analyzing, building a plan, and executing it iteratively.
        """
        # 1. Ensure incident exists or create it
        execution = db.query(WorkflowExecution).filter(WorkflowExecution.id == execution_id).first()
        if not execution or execution.status != "FAILED":
            return
            
        incident = db.query(Incident).filter(Incident.execution_id == execution_id).first()
        if not incident:
            # We must create it since ExecutionService didn't if we bypassed incident_service
            # Wait, ExecutionService.execute_workflow ALREADY calls IncidentService.analyze_execution_failure
            # So the incident should exist.
            incident_data = IncidentService.analyze_execution_failure(db, execution_id)
            incident = db.query(Incident).filter(Incident.id == incident_data["id"]).first()
            
        if incident.status in ["RECOVERED", "CLOSED"]:
            return
            
        # We loop to handle multiple autonomous retries if possible
        while True:
            # Refresh from db
            db.refresh(incident)
            
            if incident.status in ["RECOVERED", "CLOSED", "ESCALATED"]:
                break
                
            # 2. Set status = ANALYZING
            incident.status = "ANALYZING"
            db.commit()
            
            # 3. Analyze failure & Classify
            workflow = db.query(Workflow).filter(Workflow.id == incident.workflow_id).first()
            AuditService.log_event(db, "INCIDENT_ANALYZING", "Incident moved to analyzing", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
            
            # Override Incident error code classification dynamically as requested by Phase 10
            # Ensure it falls into one of the 6 categories
            error_code = incident.error_code or "UNKNOWN_ERROR"
            failure_type = AutonomousRecoveryEngine._classify_error(error_code)
            AuditService.log_event(db, "FAILURE_CLASSIFIED", f"Failure classified as {failure_type} because the external service returned {error_code}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)

            
            # Update incident with precise failure type if it differs conceptually (though UI uses error_code directly sometimes)
            
            # 4. Select recovery strategy & create plan
            # We compute current_retries
            current_retries = db.query(RecoveryAttempt).filter(
                RecoveryAttempt.incident_id == incident.id,
                RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
            ).count()
            
            max_retries = workflow.max_retries
            
            settings = SettingsService.get_settings(db)
            # Use global max retries if the workflow allows it or if it overrides the default?
            # Wait, if workflow.max_retries is null or we want global fallback:
            # Let's use the smaller or strictly workflow overriding.
            # Usually workflow.max_retries overrides global.
            config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
            effective_max_retries = config["max_retries"]
            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, config)
            AuditService.log_event(db, "RECOVERY_STRATEGY_SELECTED", f"{strategy_data['strategy']} selected because {strategy_data['reason']}", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
            
            # 5. Save recovery recommendation
            plan = db.query(RecoveryPlan).filter(RecoveryPlan.incident_id == incident.id).first()
            if not plan:
                plan = RecoveryPlan(
                    incident_id=incident.id,
                    strategy=strategy_data["strategy"],
                    reason=strategy_data["reason"],
                    confidence=strategy_data["confidence"],
                    retry_allowed=strategy_data["retry_allowed"],
                    max_retries=effective_max_retries,
                    current_retry_count=current_retries,
                    remaining_retries=max(0, effective_max_retries - current_retries),
                    recommended_delay_seconds=strategy_data["recommended_delay"],
                    human_intervention_required=strategy_data["human_intervention_required"],
                    failed_step=incident.failed_step,
                    status="PROPOSED"
                )
                db.add(plan)
            else:
                plan.strategy = strategy_data["strategy"]
                plan.reason = strategy_data["reason"]
                plan.confidence = strategy_data["confidence"]
                plan.retry_allowed = strategy_data["retry_allowed"]
                plan.max_retries = effective_max_retries
                plan.current_retry_count = current_retries
                plan.remaining_retries = max(0, effective_max_retries - current_retries)
                plan.recommended_delay_seconds = strategy_data["recommended_delay"]
                plan.human_intervention_required = strategy_data["human_intervention_required"]
                plan.status = "PROPOSED"
                
            db.commit()
            db.refresh(plan)
            
            # 6. If ESCALATE, just update incident and break
            if plan.strategy == "ESCALATE":
                plan.status = "FAILED"
                incident.status = "ESCALATED"
                db.commit()
                AuditService.log_event(db, "HUMAN_INTERVENTION_REQUIRED", "Automatic recovery is not allowed. Human intervention is required.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                AuditService.log_event(db, "INCIDENT_ESCALATED", "Incident escalated", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                
                # Create a specific recovery attempt record explaining the escalation
                attempt = RecoveryAttempt(
                    recovery_plan_id=plan.id,
                    incident_id=incident.id,
                    strategy="ESCALATE",
                    attempt_number=current_retries + 1,
                    status="ESCALATED",
                    started_at=datetime.utcnow(),
                    completed_at=datetime.utcnow(),
                    result="Automatic recovery failed after maximum retry attempts. Human intervention is required." if current_retries >= effective_max_retries else "Failure type is not automatically recoverable. Human intervention is required.",
                    error_code="ESCALATION_TRIGGERED",
                    reason=plan.reason,
                    confidence=plan.confidence,
                    retry_allowed=plan.retry_allowed,
                    current_retry_count=plan.current_retry_count,
                    max_retries=plan.max_retries,
                    remaining_retries=plan.remaining_retries,
                    recommended_delay_seconds=plan.recommended_delay_seconds
                )
                db.add(attempt)
                db.commit()
                break
                
            # 7. Execute recovery
            # We call execute_recovery_plan! Wait, execute_recovery_plan also applies delays.
            # And it returns the attempt.
            
            try:
                # Set status to RECOVERING manually before executing in case we want strict state checks
                incident.status = "RECOVERING"
                db.commit()
                AuditService.log_event(db, "RECOVERY_STARTED", f"Automatic recovery started using {plan.strategy}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                AuditService.log_event(db, "RECOVERY_RETRY", f"Recovery retry attempt {current_retries + 1} started.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)

                
                attempt = execute_recovery_plan(db, plan.id)
                # execute_recovery_plan natively executes, verifies (by returning execution SUCCESS/FAILED),
                # sets incident.status = RECOVERED or ESCALATED, and saves attempt.
                
                if attempt.status == "SUCCESS":
                    AuditService.log_event(db, "RECOVERY_VERIFIED", "Recovery verification successful.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    AuditService.log_event(db, "RECOVERY_SUCCEEDED", f"Recovery succeeded after retry attempt {current_retries + 1}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    AuditService.log_event(db, "INCIDENT_RECOVERED", "Incident marked RECOVERED", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    # Verification succeeded!
                    # execute_recovery_plan sets incident.status = RECOVERED.
                    break
                elif attempt.status == "FAILED":
                    AuditService.log_event(db, "RECOVERY_FAILED", f"Recovery failed for retry attempt {current_retries + 1}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    # Verification failed (retry failed)
                    db.refresh(incident)
                    if incident.status == "ESCALATED":
                        AuditService.log_event(db, "RETRY_LIMIT_REACHED", "Maximum retries reached.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                        AuditService.log_event(db, "INCIDENT_ESCALATED", "Incident escalated", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                        break
                    # loop continues and handles the next retry!
            except Exception as e:
                # If execution blows up
                plan.status = "FAILED"
                incident.status = "ESCALATED"
                db.commit()
                break

