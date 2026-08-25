from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..services.notification_service import NotificationService

router = APIRouter()

@router.get("")
def get_notifications(unread_only: bool = Query(False), db: Session = Depends(get_db)):
    return NotificationService.get_notifications(db, unread_only)

@router.get("/unread-count")
def get_unread_count(db: Session = Depends(get_db)):
    return {"count": NotificationService.get_unread_count(db)}

@router.post("/{notification_id}/read")
def mark_as_read(notification_id: int, db: Session = Depends(get_db)):
    return NotificationService.mark_as_read(db, notification_id)

@router.post("/read-all")
def mark_all_as_read(db: Session = Depends(get_db)):
    return NotificationService.mark_all_as_read(db)
