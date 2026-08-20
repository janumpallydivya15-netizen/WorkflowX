from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Optional
from ..models import Workflow, WorkflowStep
from ..schemas.workflow import (
    WorkflowCreate, WorkflowUpdate, WorkflowStatusUpdate,
    WorkflowStepCreate, WorkflowStepUpdate
)
from ..utils.error_handlers import APIException

class WorkflowService:
    @staticmethod
    def get_workflows(db: Session) -> List[Workflow]:
        return db.query(Workflow).all()

    @staticmethod
    def get_workflow(db: Session, workflow_id: int) -> Workflow:
        workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        if not workflow:
            raise APIException(code="NOT_FOUND", message="Workflow not found", status_code=404)
        return workflow

    @staticmethod
    def create_workflow(db: Session, workflow_in: WorkflowCreate) -> Workflow:
        workflow = Workflow(**workflow_in.model_dump())
        db.add(workflow)
        db.commit()
        db.refresh(workflow)
        return workflow

    @staticmethod
    def update_workflow(db: Session, workflow_id: int, workflow_in: WorkflowUpdate) -> Workflow:
        workflow = WorkflowService.get_workflow(db, workflow_id)
        update_data = workflow_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(workflow, key, value)
        db.commit()
        db.refresh(workflow)
        return workflow

    @staticmethod
    def update_workflow_status(db: Session, workflow_id: int, status_in: WorkflowStatusUpdate) -> Workflow:
        workflow = WorkflowService.get_workflow(db, workflow_id)
        workflow.status = status_in.status
        db.commit()
        db.refresh(workflow)
        return workflow

    @staticmethod
    def delete_workflow(db: Session, workflow_id: int):
        workflow = WorkflowService.get_workflow(db, workflow_id)
        if workflow.executions: # If there are execution records preventing deletion
             raise APIException(code="VALIDATION_ERROR", message="Cannot delete workflow with existing executions.", status_code=400)
        
        db.delete(workflow)
        db.commit()

    @staticmethod
    def get_steps(db: Session, workflow_id: int) -> List[WorkflowStep]:
        # Validate workflow exists
        WorkflowService.get_workflow(db, workflow_id)
        return db.query(WorkflowStep).filter(WorkflowStep.workflow_id == workflow_id).order_by(WorkflowStep.step_order.asc()).all()

    @staticmethod
    def get_step(db: Session, workflow_id: int, step_id: int) -> WorkflowStep:
        step = db.query(WorkflowStep).filter(
            WorkflowStep.id == step_id,
            WorkflowStep.workflow_id == workflow_id
        ).first()
        if not step:
            raise APIException(code="NOT_FOUND", message="Step not found in the given workflow", status_code=404)
        return step

    @staticmethod
    def create_step(db: Session, workflow_id: int, step_in: WorkflowStepCreate) -> WorkflowStep:
        # Validate workflow exists
        WorkflowService.get_workflow(db, workflow_id)
        
        # Check duplicate step_order
        existing = db.query(WorkflowStep).filter(
            WorkflowStep.workflow_id == workflow_id,
            WorkflowStep.step_order == step_in.step_order
        ).first()
        
        if existing:
            raise APIException(
                code="DUPLICATE_STEP_ORDER", 
                message=f"Step order {step_in.step_order} is already used by another step in this workflow.",
                status_code=400
            )

        step = WorkflowStep(workflow_id=workflow_id, **step_in.model_dump())
        db.add(step)
        db.commit()
        db.refresh(step)
        return step

    @staticmethod
    def update_step(db: Session, workflow_id: int, step_id: int, step_in: WorkflowStepUpdate) -> WorkflowStep:
        step = WorkflowService.get_step(db, workflow_id, step_id)
        
        if step_in.step_order is not None and step_in.step_order != step.step_order:
            existing = db.query(WorkflowStep).filter(
                WorkflowStep.workflow_id == workflow_id,
                WorkflowStep.step_order == step_in.step_order,
                WorkflowStep.id != step_id
            ).first()
            if existing:
                raise APIException(
                    code="DUPLICATE_STEP_ORDER", 
                    message=f"Step order {step_in.step_order} is already used by another step in this workflow.",
                    status_code=400
                )
                
        update_data = step_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(step, key, value)
        
        db.commit()
        db.refresh(step)
        return step

    @staticmethod
    def delete_step(db: Session, workflow_id: int, step_id: int):
        step = WorkflowService.get_step(db, workflow_id, step_id)
        db.delete(step)
        db.commit()
