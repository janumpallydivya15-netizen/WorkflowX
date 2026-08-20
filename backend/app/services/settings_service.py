from fastapi import HTTPException
from sqlalchemy.orm import Session
from ..models import SystemSettings
from .audit_service import AuditService

class SettingsService:
    @staticmethod
    def get_settings(db: Session):
        settings = db.query(SystemSettings).first()
        if not settings:
            settings = SystemSettings()
            db.add(settings)
            db.commit()
            db.refresh(settings)
        return settings

    @staticmethod
    def update_settings(db: Session, update_data: dict):
        settings = SettingsService.get_settings(db)
        
        # Validation
        if update_data.get('max_retries', 0) < 0:
            raise HTTPException(status_code=400, detail="Max retries cannot be negative")
        if update_data.get('initial_delay_seconds', 0) < 0:
            raise HTTPException(status_code=400, detail="Initial delay cannot be negative")
        if update_data.get('max_backoff_delay_seconds', 0) < 0:
            raise HTTPException(status_code=400, detail="Max backoff delay cannot be negative")
            
        settings.max_retries = update_data.get('max_retries', settings.max_retries)
        settings.initial_delay_seconds = update_data.get('initial_delay_seconds', settings.initial_delay_seconds)
        settings.backoff_strategy = update_data.get('backoff_strategy', settings.backoff_strategy)
        settings.max_backoff_delay_seconds = update_data.get('max_backoff_delay_seconds', settings.max_backoff_delay_seconds)
        settings.retry_enabled = update_data.get('retry_enabled', settings.retry_enabled)
        settings.auto_recovery_enabled = update_data.get('auto_recovery_enabled', settings.auto_recovery_enabled)
        
        db.commit()
        db.refresh(settings)
        
        AuditService.log_event(
            db, 
            "SETTINGS_UPDATED", 
            "System recovery configuration updated."
        )
        return settings

    @staticmethod
    def reset_settings(db: Session):
        settings = SettingsService.get_settings(db)
        settings.max_retries = 3
        settings.initial_delay_seconds = 5
        settings.backoff_strategy = "RETRY_WITH_BACKOFF"
        settings.max_backoff_delay_seconds = 60
        settings.retry_enabled = True
        settings.auto_recovery_enabled = True
        db.commit()
        db.refresh(settings)
        
        AuditService.log_event(
            db, 
            "SETTINGS_UPDATED", 
            "System recovery configuration reset to defaults."
        )
        return settings
