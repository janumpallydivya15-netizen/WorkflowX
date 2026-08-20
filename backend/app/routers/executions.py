from fastapi import APIRouter, Depends, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas.execution import ExecutionCreate, ExecutionResponse
from ..services.execution_service import ExecutionService

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "module": "executions"
    }

def trigger_autonomous_recovery(execution_id: int):
    from ..database import SessionLocal
    from ..services.recovery_engine import AutonomousRecoveryEngine
    db = SessionLocal()
    try:
        AutonomousRecoveryEngine.process_failure_async(db, execution_id)
    finally:
        db.close()

@router.post("", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
def start_execution(execution_in: ExecutionCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    execution = ExecutionService.execute_workflow(db, execution_in.workflow_id)
    if execution.status == "FAILED":
        background_tasks.add_task(trigger_autonomous_recovery, execution.id)
    return execution

@router.get("", response_model=List[ExecutionResponse])
def list_executions(db: Session = Depends(get_db)):
    return ExecutionService.get_executions(db)

@router.get("/{execution_id}", response_model=ExecutionResponse)
def get_execution(execution_id: int, db: Session = Depends(get_db)):
    return ExecutionService.get_execution(db, execution_id)

@router.post("/{execution_id}/cancel", response_model=ExecutionResponse)
def cancel_execution(execution_id: int, db: Session = Depends(get_db)):
    return ExecutionService.cancel_execution(db, execution_id)
