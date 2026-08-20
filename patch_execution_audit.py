import re

with open('backend/app/services/execution_service.py', 'r') as f:
    content = f.read()

import_statement = "from .audit_service import AuditService\n"
if "from .audit_service import AuditService" not in content:
    content = import_statement + content

# 1. execution = WorkflowExecution(workflow_id=workflow_id, status="RUNNING")
#    db.add(execution)
#    db.commit()
old_start = """        execution = WorkflowExecution(workflow_id=workflow_id, status="RUNNING")
        db.add(execution)
        db.commit()
        db.refresh(execution)"""
new_start = """        execution = WorkflowExecution(workflow_id=workflow_id, status="RUNNING")
        db.add(execution)
        db.commit()
        db.refresh(execution)
        AuditService.log_event(db, "WORKFLOW_STARTED", f"Workflow execution started", workflow_id=workflow_id, execution_id=execution.id)"""

if "WORKFLOW_STARTED" not in content:
    content = content.replace(old_start, new_start)

# 2. execution.status = "FAILED"
#    ...
#    db.commit()
#    return execution
old_fail = """                execution.error_message = f"{error_code}: {error_message}"
                execution.completed_at = datetime.utcnow()
                db.commit()

                from .incident_service import IncidentService"""
new_fail = """                execution.error_message = f"{error_code}: {error_message}"
                execution.completed_at = datetime.utcnow()
                db.commit()
                AuditService.log_event(db, "WORKFLOW_FAILED", f"Workflow execution failed: {error_message}", workflow_id=workflow.id, execution_id=execution.id)

                from .incident_service import IncidentService"""

if "WORKFLOW_FAILED" not in content:
    content = content.replace(old_fail, new_fail)

# 3. execution.status = "SUCCESS"
old_success = """        # All steps succeeded
        execution.status = "SUCCESS"
        execution.completed_at = datetime.utcnow()
        db.commit()
        return execution"""
new_success = """        # All steps succeeded
        execution.status = "SUCCESS"
        execution.completed_at = datetime.utcnow()
        db.commit()
        AuditService.log_event(db, "WORKFLOW_COMPLETED", f"Workflow execution completed successfully", workflow_id=workflow.id, execution_id=execution.id)
        return execution"""

if "WORKFLOW_COMPLETED" not in content:
    content = content.replace(old_success, new_success)

with open('backend/app/services/execution_service.py', 'w') as f:
    f.write(content)
print("Successfully patched ExecutionService with auditing")
