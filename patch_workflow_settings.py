import re

with open('backend/app/models/__init__.py', 'r') as f:
    content = f.read()

# Add recovery_strategy and auto_recovery_enabled to Workflow model
old_workflow_cols = """    criticality = Column(String, default="MEDIUM")
    max_retries = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.utcnow)"""

new_workflow_cols = """    criticality = Column(String, default="MEDIUM")
    max_retries = Column(Integer, default=3)
    recovery_strategy = Column(String, nullable=True) # nullable means use global
    auto_recovery_enabled = Column(Boolean, nullable=True) # nullable means use global
    created_at = Column(DateTime, default=datetime.utcnow)"""

if "recovery_strategy = Column" not in content:
    content = content.replace(old_workflow_cols, new_workflow_cols)
    with open('backend/app/models/__init__.py', 'w') as f:
        f.write(content)
    print("Patched Workflow model")
else:
    print("Already patched Workflow model")

# Update schema
with open('backend/app/schemas/workflow.py', 'r') as f:
    schema = f.read()

old_schema_resp = """    criticality: str
    max_retries: int
    created_at: datetime"""

new_schema_resp = """    criticality: str
    max_retries: int
    recovery_strategy: Optional[str] = None
    auto_recovery_enabled: Optional[bool] = None
    created_at: datetime"""

if "recovery_strategy: Optional[str]" not in schema:
    schema = schema.replace(old_schema_resp, new_schema_resp)

old_schema_upd = """    criticality: Optional[str] = None
    max_retries: Optional[int] = None

    @field_validator('name')"""

new_schema_upd = """    criticality: Optional[str] = None
    max_retries: Optional[int] = None
    recovery_strategy: Optional[str] = None
    auto_recovery_enabled: Optional[bool] = None

    @field_validator('name')"""

if "recovery_strategy: Optional[str]" not in schema:
    schema = schema.replace(old_schema_upd, new_schema_upd)

with open('backend/app/schemas/workflow.py', 'w') as f:
    f.write(schema)
print("Patched Workflow schema")

# Update workflow_service
with open('backend/app/services/workflow_service.py', 'r') as f:
    ws = f.read()

old_ws_upd = """        if workflow_in.name is not None:
            workflow.name = workflow_in.name
        if workflow_in.description is not None:
            workflow.description = workflow_in.description
        if workflow_in.criticality is not None:
            workflow.criticality = workflow_in.criticality
        if workflow_in.max_retries is not None:
            workflow.max_retries = workflow_in.max_retries

        db.commit()"""

new_ws_upd = """        if workflow_in.name is not None:
            workflow.name = workflow_in.name
        if workflow_in.description is not None:
            workflow.description = workflow_in.description
        if workflow_in.criticality is not None:
            workflow.criticality = workflow_in.criticality
        if workflow_in.max_retries is not None:
            workflow.max_retries = workflow_in.max_retries
        if hasattr(workflow_in, 'recovery_strategy') and workflow_in.recovery_strategy is not None:
            workflow.recovery_strategy = workflow_in.recovery_strategy
        if hasattr(workflow_in, 'auto_recovery_enabled') and workflow_in.auto_recovery_enabled is not None:
            workflow.auto_recovery_enabled = workflow_in.auto_recovery_enabled

        db.commit()
        from .audit_service import AuditService
        AuditService.log_event(db, "SETTINGS_UPDATED", f"Workflow {workflow.id} settings updated", workflow_id=workflow.id)"""

if "workflow.recovery_strategy = workflow_in.recovery_strategy" not in ws:
    ws = ws.replace(old_ws_upd, new_ws_upd)
    with open('backend/app/services/workflow_service.py', 'w') as f:
        f.write(ws)
    print("Patched WorkflowService")
