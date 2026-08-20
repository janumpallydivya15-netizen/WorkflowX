from sqlalchemy import Column, Integer, String, Boolean
from ..database import Base

class SystemSettings(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    max_retries = Column(Integer, default=3)
    initial_delay_seconds = Column(Integer, default=5)
    backoff_strategy = Column(String, default="RETRY_WITH_BACKOFF")
    max_backoff_delay_seconds = Column(Integer, default=60)
    retry_enabled = Column(Boolean, default=True)
    auto_recovery_enabled = Column(Boolean, default=True)
