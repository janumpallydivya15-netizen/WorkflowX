from .audit_service import AuditService
from sqlalchemy.orm import Session
from datetime import datetime
import time
from typing import List

from ..models import Workflow, WorkflowStep, WorkflowExecution, Incident
from ..utils.error_handlers import APIException

class ExecutionService:
    @staticmethod
    def get_executions(db: Session) -> List[WorkflowExecution]:
        return db.query(WorkflowExecution).order_by(WorkflowExecution.started_at.desc()).all()

    @staticmethod
    def get_execution(db: Session, execution_id: int) -> WorkflowExecution:
        execution = db.query(WorkflowExecution).filter(WorkflowExecution.id == execution_id).first()
        if not execution:
            raise APIException(code="NOT_FOUND", message="Execution not found", status_code=404)
        return execution

    @staticmethod
    def execute_workflow(db: Session, workflow_id: int) -> WorkflowExecution:
        workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        
        if not workflow:
            raise APIException(code="NOT_FOUND", message="Workflow not found", status_code=404)
            
        if workflow.status != "ACTIVE":
            raise APIException(
                code="WORKFLOW_NOT_ACTIVE", 
                message="Only active workflows can be executed.", 
                status_code=400
            )

        steps = db.query(WorkflowStep).filter(
            WorkflowStep.workflow_id == workflow_id,
            WorkflowStep.is_enabled == True
        ).order_by(WorkflowStep.step_order.asc()).all()

        if not steps:
            raise APIException(
                code="NO_ENABLED_STEPS", 
                message="The workflow has no enabled steps to execute.", 
                status_code=400
            )

        execution = WorkflowExecution(
            workflow_id=workflow_id,
            status="RUNNING",
            started_at=datetime.utcnow()
        )
        db.add(execution)
        db.commit()
        db.refresh(execution)

        for step in steps:
            execution.current_step = step.name
            db.commit()

            config = step.configuration or {}
            if isinstance(config, str):
                import json
                try:
                    config = json.loads(config)
                except:
                    config = {}

            simulated_result = config.get("simulated_result", "SUCCESS")
            simulated_delay = config.get("simulated_delay", 0)

            # Cap delay for safety
            if isinstance(simulated_delay, (int, float)) and simulated_delay > 0:
                simulated_delay = min(simulated_delay, 10)
                time.sleep(simulated_delay)

            if simulated_result in ("FAILURE", "TIMEOUT"):
                execution.status = "FAILED"
                
                if simulated_result == "TIMEOUT":
                    error_code = config.get("error_code", "TIMEOUT")
                    error_message = config.get("error_message", "Step execution timed out")
                    severity = "MEDIUM"
                else:
                    error_code = config.get("error_code", "UNKNOWN_ERROR")
                    error_message = config.get("error_message", "Simulated workflow step failure")
                    severity = "MEDIUM" if error_code == "API_503" else "HIGH"

                execution.error_message = f"{error_code}: {error_message}"
                execution.completed_at = datetime.utcnow()
                db.commit()
                AuditService.log_event(db, "WORKFLOW_FAILED", f"Workflow execution failed: {error_message}", workflow_id=workflow.id, execution_id=execution.id)

                from .incident_service import IncidentService
                IncidentService.analyze_execution_failure(db, execution.id)

                return execution
        
        # All steps succeeded
        execution.status = "SUCCESS"
        execution.completed_at = datetime.utcnow()
        db.commit()
        AuditService.log_event(db, "WORKFLOW_COMPLETED", f"Workflow execution completed successfully", workflow_id=workflow.id, execution_id=execution.id)
        return execution

    @staticmethod
    def resume_execution(db: Session, execution_id: int, from_step: str = None) -> WorkflowExecution:
        execution = ExecutionService.get_execution(db, execution_id)
        if execution.status == "SUCCESS":
            raise APIException(code="INVALID_STATE", message="Execution already successful.", status_code=400)
            
        workflow = db.query(Workflow).filter(Workflow.id == execution.workflow_id).first()
        steps = db.query(WorkflowStep).filter(
            WorkflowStep.workflow_id == workflow.id,
            WorkflowStep.is_enabled == True
        ).order_by(WorkflowStep.step_order.asc()).all()

        # Find starting point
        start_idx = 0
        if from_step:
            for i, s in enumerate(steps):
                if s.name == from_step:
                    start_idx = i
                    break
        
        execution.status = "RUNNING"
        execution.error_message = None
        db.commit()

        for step in steps[start_idx:]:
            execution.current_step = step.name
            db.commit()

            config = step.configuration or {}
            if isinstance(config, str):
                import json
                try:
                    config = json.loads(config)
                except:
                    config = {}

            simulated_result = config.get("simulated_result", "SUCCESS")
            simulated_delay = config.get("simulated_delay", 0)

            if isinstance(simulated_delay, (int, float)) and simulated_delay > 0:
                simulated_delay = min(simulated_delay, 10)
                time.sleep(simulated_delay)

            if simulated_result in ("FAILURE", "TIMEOUT"):
                execution.status = "FAILED"
                if simulated_result == "TIMEOUT":
                    error_code = config.get("error_code", "TIMEOUT")
                    error_message = config.get("error_message", "Step execution timed out")
                else:
                    error_code = config.get("error_code", "UNKNOWN_ERROR")
                    error_message = config.get("error_message", "Simulated workflow step failure")

                execution.error_message = f"{error_code}: {error_message}"
                execution.completed_at = datetime.utcnow()
                db.commit()
                return execution
        
        # All steps succeeded
        execution.status = "SUCCESS"
        execution.completed_at = datetime.utcnow()
        db.commit()
        AuditService.log_event(db, "WORKFLOW_COMPLETED", f"Workflow execution completed successfully", workflow_id=workflow.id, execution_id=execution.id)
        return execution

    @staticmethod
    def cancel_execution(db: Session, execution_id: int) -> WorkflowExecution:
        execution = ExecutionService.get_execution(db, execution_id)
        if execution.status != "RUNNING":
            raise APIException(
                code="VALIDATION_ERROR", 
                message=f"Cannot cancel execution in {execution.status} status", 
                status_code=400
            )
        execution.status = "CANCELLED"
        execution.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(execution)
        return execution
