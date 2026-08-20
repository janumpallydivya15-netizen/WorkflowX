from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class IncidentBase(BaseModel):
    pass

class IncidentResponse(BaseModel):
    id: int
    workflow_id: int
    execution_id: int
    failed_step: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    severity: str
    status: str
    created_at: datetime
    resolved_at: Optional[datetime] = None
    failure_type: str

    class Config:
        from_attributes = True

class IncidentIntelligenceResponse(BaseModel):
    incident_id: int
    workflow_id: int
    execution_id: int
    failed_step: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    severity: str
    status: str
    failure_type: str
    context: dict
