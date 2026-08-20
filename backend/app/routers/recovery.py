from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.recovery import RecoveryPlanResponse, RecoveryPlanCreate
from ..services import recovery_service

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "module": "recovery"
    }

@router.post("/plan/{incident_id}", response_model=RecoveryPlanResponse)
def analyze_recovery_plan(incident_id: int, db: Session = Depends(get_db)):
    try:
        plan = recovery_service.create_or_update_recovery_plan(db, incident_id)
        return plan
    except HTTPException as e:
        raise e
    except Exception as e:
        # Prevent exposing raw DB error stacktraces
        raise HTTPException(status_code=500, detail="Internal Server Error: Unable to generate recovery plan.")

@router.get("/plan/{incident_id}", response_model=RecoveryPlanResponse)
def get_recovery_plan(incident_id: int, db: Session = Depends(get_db)):
    plan = recovery_service.get_recovery_plan(db, incident_id)
    if not plan:
        raise HTTPException(status_code=404, detail="No recovery plan found for this incident.")
    return plan

from ..schemas.recovery import RecoveryAttemptResponse
from typing import List

@router.post("/execute/{plan_id}", response_model=RecoveryAttemptResponse)
def execute_recovery_plan(plan_id: int, db: Session = Depends(get_db)):
    try:
        attempt = recovery_service.execute_recovery_plan(db, plan_id)
        return attempt
    except HTTPException as e:
        raise e
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@router.get("/attempts/{incident_id}", response_model=List[RecoveryAttemptResponse])
def get_recovery_attempts(incident_id: int, db: Session = Depends(get_db)):
    return recovery_service.get_recovery_attempts(db, incident_id)



@router.get("/history")
def get_recovery_history(db: Session = Depends(get_db)):
    return recovery_service.get_all_recovery_history(db)
