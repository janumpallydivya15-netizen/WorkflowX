from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum

class RecoveryStrategy(str, Enum):
    RETRY = "RETRY"
    RETRY_WITH_BACKOFF = "RETRY_WITH_BACKOFF"
    SKIP_STEP = "SKIP_STEP"
    RESTART_WORKFLOW = "RESTART_WORKFLOW"
    ESCALATE = "ESCALATE"
    NO_ACTION = "NO_ACTION"

class RecoveryPlanBase(BaseModel):
    incident_id: int
    strategy: RecoveryStrategy
    reason: str
    confidence: float
    retry_allowed: bool
    current_retry_count: int
    max_retries: int
    remaining_retries: int
    recommended_delay_seconds: int
    human_intervention_required: bool
    failed_step: Optional[str] = None
    previous_step: Optional[str] = None
    next_step: Optional[str] = None
    status: str = "PROPOSED"

class RecoveryPlanCreate(RecoveryPlanBase):
    pass

class RecoveryPlanResponse(RecoveryPlanBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class RecoveryAttemptBase(BaseModel):
    recovery_plan_id: Optional[int]
    incident_id: int
    strategy: RecoveryStrategy
    attempt_number: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    result: Optional[str] = None

class RecoveryAttemptResponse(RecoveryAttemptBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
