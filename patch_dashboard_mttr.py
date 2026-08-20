import re

with open('backend/app/services/dashboard_service.py', 'r') as f:
    content = f.read()

# Replace global MTTR calculation
old_mttr = """    # Incident Resolution Time & MTTR
    recovered_incs = db.query(Incident).filter(Incident.status == 'RECOVERED', Incident.resolved_at.isnot(None)).all()
    mttr_seconds = 0
    if recovered_incs:
        total_time = sum((inc.resolved_at - inc.created_at).total_seconds() for inc in recovered_incs)
        mttr_seconds = total_time / len(recovered_incs)"""

new_mttr = """    # Incident Resolution Time & MTTR
    # Incident Resolution Time is not MTTR.
    # MTTR is average successful recovery duration
    successful_attempts = db.query(RecoveryAttempt).filter(RecoveryAttempt.status == 'SUCCESS', RecoveryAttempt.completed_at.isnot(None), RecoveryAttempt.started_at.isnot(None)).all()
    mttr_seconds = 0
    if successful_attempts:
        total_duration = sum((att.completed_at - att.started_at).total_seconds() for att in successful_attempts)
        mttr_seconds = total_duration / len(successful_attempts)"""

if "successful_attempts = db.query" not in content:
    content = content.replace(old_mttr, new_mttr)

# Replace workflow-specific MTTR calculation
old_wf_mttr = """        # wf_mttr
        wf_recs = [inc for inc in recovered_incs if inc.workflow_id == wf.id]
        wf_mttr = 0
        if wf_recs:
            wf_mttr = sum((inc.resolved_at - inc.created_at).total_seconds() for inc in wf_recs) / len(wf_recs)"""

new_wf_mttr = """        # wf_mttr
        wf_attempts = [att for att in successful_attempts if att.incident_id in [inc.id for inc in db.query(Incident.id).filter(Incident.workflow_id == wf.id).all()]]
        wf_mttr = 0
        if wf_attempts:
            wf_mttr = sum((att.completed_at - att.started_at).total_seconds() for att in wf_attempts) / len(wf_attempts)"""

if "wf_attempts = [att for att in successful_attempts" not in content:
    content = content.replace(old_wf_mttr, new_wf_mttr)

with open('backend/app/services/dashboard_service.py', 'w') as f:
    f.write(content)
print("Successfully patched MTTR in dashboard_service.py")
