from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class ExecutionCreate(BaseModel):
    workflow_id: int

class ExecutionResponse(BaseModel):
    id: int
    workflow_id: int
    status: str
    current_step: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
