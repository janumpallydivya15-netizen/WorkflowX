import re

with open('backend/app/services/incident_service.py', 'r') as f:
    content = f.read()

import_statement = "from .audit_service import AuditService\n"
if "from .audit_service import AuditService" not in content:
    content = import_statement + content

# Incident Creation
old_inc = """        db.add(incident)
        db.commit()
        db.refresh(incident)
        
        return incident.to_dict()"""
new_inc = """        db.add(incident)
        db.commit()
        db.refresh(incident)
        
        AuditService.log_event(db, "INCIDENT_CREATED", "Incident created", incident_id=incident.id, workflow_id=workflow.id, execution_id=execution.id)
        
        return incident.to_dict()"""

if "INCIDENT_CREATED" not in content:
    content = content.replace(old_inc, new_inc)
    with open('backend/app/services/incident_service.py', 'w') as f:
        f.write(content)
    print("Successfully patched IncidentService with auditing")
else:
    print("Already patched")
