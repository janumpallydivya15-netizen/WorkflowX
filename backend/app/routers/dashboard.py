from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import dashboard_service

router = APIRouter()

@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    return dashboard_service.get_dashboard_summary(db)

@router.get("/recent-activity")
def get_recent_activity(db: Session = Depends(get_db)):
    return dashboard_service.get_recent_activity(db)
