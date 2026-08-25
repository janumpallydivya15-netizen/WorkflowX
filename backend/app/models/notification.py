from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from ..database import Base

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    event_type = Column(String, nullable=False, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=True)
    severity = Column(String, default="INFO")
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)

    incident = relationship("Incident")
    workflow = relationship("Workflow")
