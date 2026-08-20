from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas.workflow import (
    WorkflowCreate, WorkflowUpdate, WorkflowStatusUpdate, WorkflowResponse,
    WorkflowStepCreate, WorkflowStepUpdate, WorkflowStepResponse
)
from ..services.workflow_service import WorkflowService

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "module": "workflows"
    }

@router.post("", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
def create_workflow(workflow_in: WorkflowCreate, db: Session = Depends(get_db)):
    return WorkflowService.create_workflow(db, workflow_in)

@router.get("", response_model=List[WorkflowResponse])
def list_workflows(db: Session = Depends(get_db)):
    return WorkflowService.get_workflows(db)

@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
    return WorkflowService.get_workflow(db, workflow_id)

@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(workflow_id: int, workflow_in: WorkflowUpdate, db: Session = Depends(get_db)):
    return WorkflowService.update_workflow(db, workflow_id, workflow_in)

@router.patch("/{workflow_id}/status", response_model=WorkflowResponse)
def enable_disable_workflow(workflow_id: int, status_in: WorkflowStatusUpdate, db: Session = Depends(get_db)):
    return WorkflowService.update_workflow_status(db, workflow_id, status_in)

@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow(workflow_id: int, db: Session = Depends(get_db)):
    WorkflowService.delete_workflow(db, workflow_id)
    return None

@router.post("/{workflow_id}/steps", response_model=WorkflowStepResponse, status_code=status.HTTP_201_CREATED)
def create_step(workflow_id: int, step_in: WorkflowStepCreate, db: Session = Depends(get_db)):
    return WorkflowService.create_step(db, workflow_id, step_in)

@router.get("/{workflow_id}/steps", response_model=List[WorkflowStepResponse])
def list_steps(workflow_id: int, db: Session = Depends(get_db)):
    return WorkflowService.get_steps(db, workflow_id)

@router.get("/{workflow_id}/steps/{step_id}", response_model=WorkflowStepResponse)
def get_step(workflow_id: int, step_id: int, db: Session = Depends(get_db)):
    return WorkflowService.get_step(db, workflow_id, step_id)

@router.put("/{workflow_id}/steps/{step_id}", response_model=WorkflowStepResponse)
def update_step(workflow_id: int, step_id: int, step_in: WorkflowStepUpdate, db: Session = Depends(get_db)):
    return WorkflowService.update_step(db, workflow_id, step_id, step_in)

@router.delete("/{workflow_id}/steps/{step_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_step(workflow_id: int, step_id: int, db: Session = Depends(get_db)):
    WorkflowService.delete_step(db, workflow_id, step_id)
    return None
