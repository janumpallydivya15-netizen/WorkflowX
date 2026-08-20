from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..services.settings_service import SettingsService
from pydantic import BaseModel
from typing import Optional

class SettingsResponse(BaseModel):
    id: int
    max_retries: int
    initial_delay_seconds: int
    backoff_strategy: str
    max_backoff_delay_seconds: int
    retry_enabled: bool
    auto_recovery_enabled: bool

    class Config:
        from_attributes = True

class SettingsUpdate(BaseModel):
    max_retries: Optional[int] = None
    initial_delay_seconds: Optional[int] = None
    backoff_strategy: Optional[str] = None
    max_backoff_delay_seconds: Optional[int] = None
    retry_enabled: Optional[bool] = None
    auto_recovery_enabled: Optional[bool] = None

router = APIRouter()

@router.get("", response_model=SettingsResponse)
def get_settings(db: Session = Depends(get_db)):
    return SettingsService.get_settings(db)

@router.put("", response_model=SettingsResponse)
def update_settings(data: SettingsUpdate, db: Session = Depends(get_db)):
    # dump non-none properly
    try:
        update_data = data.model_dump(exclude_unset=True)
    except AttributeError:
        # Fallback for older Pydantic
        update_data = data.dict(exclude_unset=True)
    return SettingsService.update_settings(db, update_data)

@router.post("/reset", response_model=SettingsResponse)
def reset_settings(db: Session = Depends(get_db)):
    return SettingsService.reset_settings(db)
