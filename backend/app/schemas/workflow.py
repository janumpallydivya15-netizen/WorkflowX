from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime

class WorkflowStepCreate(BaseModel):
    name: str
    step_order: int
    step_type: str
    configuration: Optional[Dict[str, Any]] = None
    is_enabled: bool = True

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('Step name cannot be empty')
        return v.strip()

    @field_validator('step_order')
    @classmethod
    def validate_order(cls, v: int) -> int:
        if v < 1:
            raise ValueError('step_order must be at least 1')
        return v

    @field_validator('step_type')
    @classmethod
    def validate_step_type(cls, v: str) -> str:
        allowed = {"SIMULATED", "API", "DATABASE", "TRANSFORM"}
        if v not in allowed:
            raise ValueError(f'Invalid step type. Allowed: {allowed}')
        return v

class WorkflowStepUpdate(BaseModel):
    name: Optional[str] = None
    step_order: Optional[int] = None
    step_type: Optional[str] = None
    configuration: Optional[Dict[str, Any]] = None
    is_enabled: Optional[bool] = None

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Step name cannot be empty')
            return v.strip()
        return v

    @field_validator('step_order')
    @classmethod
    def validate_order(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 1:
            raise ValueError('step_order must be at least 1')
        return v
    
    @field_validator('step_type')
    @classmethod
    def validate_step_type(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            allowed = {"SIMULATED", "API", "DATABASE", "TRANSFORM"}
            if v not in allowed:
                raise ValueError(f'Invalid step type. Allowed: {allowed}')
        return v

class WorkflowStepResponse(BaseModel):
    id: int
    workflow_id: int
    name: str
    step_order: int
    step_type: str
    configuration: Optional[Dict[str, Any]] = None
    is_enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True

class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    criticality: str = "MEDIUM"
    max_retries: Optional[int] = None

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('Workflow name cannot be empty')
        return v.strip()
    
    @field_validator('criticality')
    @classmethod
    def validate_criticality(cls, v: str) -> str:
        allowed = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
        if v not in allowed:
            raise ValueError(f'Invalid criticality. Allowed: {allowed}')
        return v

    @field_validator('max_retries')
    @classmethod
    def validate_retries(cls, v: int) -> int:
        if v < 0 or v > 10:
            raise ValueError('max_retries must be between 0 and 10')
        return v

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    criticality: Optional[str] = None
    max_retries: Optional[int] = None

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Workflow name cannot be empty')
            return v.strip()
        return v

    @field_validator('criticality')
    @classmethod
    def validate_criticality(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            allowed = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
            if v not in allowed:
                raise ValueError(f'Invalid criticality. Allowed: {allowed}')
        return v
    
    @field_validator('max_retries')
    @classmethod
    def validate_retries(cls, v: Optional[int]) -> Optional[int]:
        if v is not None:
            if v < 0 or v > 10:
                raise ValueError('max_retries must be between 0 and 10')
        return v

class WorkflowStatusUpdate(BaseModel):
    status: str

    @field_validator('status')
    @classmethod
    def validate_status(cls, v: str) -> str:
        allowed = {"ACTIVE", "PAUSED", "DISABLED"}
        if v not in allowed:
            raise ValueError(f'Invalid status. Allowed: {allowed}')
        return v

class WorkflowResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    status: str
    criticality: str
    max_retries: Optional[int] = None
    recovery_strategy: Optional[str] = None
    auto_recovery_enabled: Optional[bool] = None
    created_at: datetime
    updated_at: datetime
    steps: Optional[List[WorkflowStepResponse]] = None

    class Config:
        from_attributes = True
