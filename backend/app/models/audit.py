from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from ..database import Base

class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=True)
    execution_id = Column(Integer, ForeignKey("workflow_executions.id"), nullable=True)
    event_type = Column(String, index=True)
    message = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=func.now())
    metadata_json = Column(Text, nullable=True)
