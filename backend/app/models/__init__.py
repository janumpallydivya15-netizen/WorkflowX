from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean, Float
from sqlalchemy.orm import relationship, validates
from ..database import Base

class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="ACTIVE")
    criticality = Column(String, default="MEDIUM")
    max_retries = Column(Integer, default=3)
    recovery_strategy = Column(String, nullable=True) # nullable means use global
    auto_recovery_enabled = Column(Boolean, nullable=True) # nullable means use global
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    steps = relationship("WorkflowStep", back_populates="workflow", cascade="all, delete-orphan")
    executions = relationship("WorkflowExecution", back_populates="workflow", cascade="all, delete-orphan")
    incidents = relationship("Incident", back_populates="workflow", cascade="all, delete-orphan")

    @validates('name')
    def validate_name(self, key, name):
        if not name or not name.strip():
            raise ValueError("Workflow name cannot be empty")
        return name

    @validates('max_retries')
    def validate_max_retries(self, key, max_retries):
        if max_retries is not None and max_retries < 0:
            raise ValueError("max_retries cannot be negative")
        return max_retries


class WorkflowStep(Base):
    __tablename__ = "workflow_steps"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    name = Column(String, nullable=False)
    step_order = Column(Integer, nullable=False)
    step_type = Column(String, nullable=False)
    configuration = Column(JSON, nullable=True)
    is_enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    workflow = relationship("Workflow", back_populates="steps")


class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    status = Column(String, default="PENDING")
    current_step = Column(String, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)

    workflow = relationship("Workflow", back_populates="executions")
    incidents = relationship("Incident", back_populates="execution", cascade="all, delete-orphan")

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    execution_id = Column(Integer, ForeignKey("workflow_executions.id"), nullable=True)
    failed_step = Column(String, nullable=True)
    error_code = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    root_cause = Column(Text, nullable=True)
    severity = Column(String, default="HIGH")
    status = Column(String, default="OPEN")
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    workflow = relationship("Workflow", back_populates="incidents")
    execution = relationship("WorkflowExecution", back_populates="incidents")
    recovery_attempts = relationship("RecoveryAttempt", back_populates="incident", cascade="all, delete-orphan")
    recovery_plan = relationship("RecoveryPlan", back_populates="incident", uselist=False, cascade="all, delete-orphan")


class RecoveryAttempt(Base):
    __tablename__ = "recovery_attempts"

    id = Column(Integer, primary_key=True, index=True)
    recovery_plan_id = Column(Integer, ForeignKey("recovery_plans.id"), nullable=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False)
    strategy = Column(String, nullable=False)
    attempt_number = Column(Integer, nullable=False)
    status = Column(String, default="PENDING")
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_code = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    result = Column(Text, nullable=True)
    
    # Snapshot fields for accurate history
    reason = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    retry_allowed = Column(Boolean, nullable=True)
    current_retry_count = Column(Integer, nullable=True)
    max_retries = Column(Integer, nullable=True)
    remaining_retries = Column(Integer, nullable=True)
    recommended_delay_seconds = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    incident = relationship("Incident", back_populates="recovery_attempts")
    plan = relationship("RecoveryPlan", back_populates="attempts")

class RecoveryPlan(Base):
    __tablename__ = "recovery_plans"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, unique=True)
    strategy = Column(String, nullable=False)
    reason = Column(Text, nullable=False)
    confidence = Column(Float, nullable=False)
    retry_allowed = Column(Boolean, default=False)
    current_retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=0)
    remaining_retries = Column(Integer, default=0)
    recommended_delay_seconds = Column(Integer, default=0)
    human_intervention_required = Column(Boolean, default=False)
    failed_step = Column(String, nullable=True)
    previous_step = Column(String, nullable=True)
    next_step = Column(String, nullable=True)
    status = Column(String, default="PROPOSED")
    created_at = Column(DateTime, default=datetime.utcnow)

    incident = relationship("Incident", back_populates="recovery_plan", uselist=False)
    attempts = relationship("RecoveryAttempt", back_populates="plan", cascade="all, delete-orphan")

from .audit import AuditEvent

from .settings import SystemSettings
from .notification import Notification
