import re

with open('backend/app/routers/incidents.py', 'r') as f:
    content = f.read()

new_endpoint = """
@router.get("/{incident_id}/timeline")
def get_incident_timeline(incident_id: int, db: Session = Depends(get_db)):
    from ..services.audit_service import AuditService
    return AuditService.get_events(db, incident_id=incident_id)
"""

if "def get_incident_timeline" not in content:
    content += new_endpoint
    with open('backend/app/routers/incidents.py', 'w') as f:
        f.write(content)
    print("Successfully patched incidents.py")
else:
    print("Already patched")
