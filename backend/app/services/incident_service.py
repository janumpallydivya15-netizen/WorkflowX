from .audit_service import AuditService
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any

from ..models import WorkflowExecution, Incident, Workflow, WorkflowStep
from ..utils.error_handlers import APIException

class IncidentService:
    @staticmethod
    def _normalize_error_code(error_code: str) -> str:
        if not error_code:
            return ""
        return error_code.strip().upper().replace("-", "_")
        
    @staticmethod
    def _classify_failure(error_code: str) -> str:
        from .recovery_engine import AutonomousRecoveryEngine
        return AutonomousRecoveryEngine._classify_error(error_code)

    @staticmethod
    def _determine_severity(failure_type: str, workflow_criticality: str) -> str:
        # Basic deterministic rule
        if workflow_criticality == "CRITICAL":
            return "CRITICAL"
        if failure_type in ["AUTHENTICATION_FAILURE", "DATABASE_FAILURE"]:
            return "HIGH"
        if failure_type in ["API_FAILURE", "TIMEOUT"]:
            return "MEDIUM"
        return "LOW"

    @staticmethod
    def analyze_execution_failure(db: Session, execution_id: int) -> Dict[str, Any]:
        execution = db.query(WorkflowExecution).filter(WorkflowExecution.id == execution_id).first()
        if not execution:
            raise APIException(code="NOT_FOUND", message="Execution not found", status_code=404)
            
        if execution.status != "FAILED":
            raise APIException(code="INVALID_STATE", message="Execution is not in FAILED status", status_code=400)
            
        workflow = db.query(Workflow).filter(Workflow.id == execution.workflow_id).first()
        if not workflow:
            raise APIException(code="NOT_FOUND", message="Workflow not found", status_code=404)
            
        # Error code parsing from execution error_message which was stored as "error_code: error_message"
        raw_error = execution.error_message or ""
        parts = raw_error.split(":", 1)
        error_code = parts[0].strip() if len(parts) > 1 else raw_error.strip()
        error_msg = parts[1].strip() if len(parts) > 1 else raw_error.strip()
        
        failure_type = IncidentService._classify_failure(error_code)
        severity = IncidentService._determine_severity(failure_type, workflow.criticality)
        
        context = {
            "workflow_name": workflow.name,
            "failed_step": execution.current_step,
            "failure_type": failure_type,
            "error_code": error_code,
            "error_message": error_msg,
            "severity": severity,
            "criticality": workflow.criticality
        }
        
        incident = db.query(Incident).filter(Incident.execution_id == execution_id).first()
        if not incident:
            incident = Incident(
                workflow_id=workflow.id,
                execution_id=execution.id,
                failed_step=execution.current_step,
                error_code=error_code,
                error_message=error_msg,
                severity=severity,
                status="OPEN",
                created_at=datetime.utcnow()
            )
            db.add(incident)
            db.commit()
            db.refresh(incident)
            
        return {
            "incident_id": incident.id,
            "workflow_id": incident.workflow_id,
            "execution_id": incident.execution_id,
            "failed_step": incident.failed_step,
            "error_code": incident.error_code,
            "error_message": incident.error_message,
            "severity": incident.severity,
            "status": incident.status,
            "failure_type": failure_type,
            "context": context
        }

    @staticmethod
    def get_incidents(db: Session) -> list:
        incidents = db.query(Incident).order_by(Incident.created_at.desc()).all()
        results = []
        for inc in incidents:
            failure_type = IncidentService._classify_failure(inc.error_code)
            results.append({
                "id": inc.id,
                "workflow_id": inc.workflow_id,
                "execution_id": inc.execution_id,
                "failed_step": inc.failed_step,
                "error_code": inc.error_code,
                "error_message": inc.error_message,
                "severity": inc.severity,
                "status": inc.status,
                "created_at": inc.created_at,
                "resolved_at": inc.resolved_at,
                "failure_type": failure_type
            })
        return results

    @staticmethod
    def get_incident(db: Session, incident_id: int):
        inc = db.query(Incident).filter(Incident.id == incident_id).first()
        if not inc:
            raise APIException(code="NOT_FOUND", message="Incident not found", status_code=404)
            
        failure_type = IncidentService._classify_failure(inc.error_code)
        
        return {
            "id": inc.id,
            "workflow_id": inc.workflow_id,
            "execution_id": inc.execution_id,
            "failed_step": inc.failed_step,
            "error_code": inc.error_code,
            "error_message": inc.error_message,
            "severity": inc.severity,
            "status": inc.status,
            "created_at": inc.created_at,
            "resolved_at": inc.resolved_at,
            "failure_type": failure_type
        }
