import re

with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

# SKIP_STEP (next_step)
old_skip = """                if retry_exec.status == "SUCCESS":
                    incident.status = "RECOVERED"
"""
new_skip = """                if retry_exec.status == "SUCCESS":
                    incident.status = "RECOVERED"
                    incident.resolved_at = datetime.utcnow()
                    plan.human_intervention_required = False
"""

# SKIP_STEP (no next_step)
old_skip2 = """            else:
                incident.status = "RECOVERED"
"""
new_skip2 = """            else:
                incident.status = "RECOVERED"
                incident.resolved_at = datetime.utcnow()
                plan.human_intervention_required = False
"""

# RESTART_WORKFLOW
old_restart = """            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after restarting workflow."
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
"""
new_restart = """            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after restarting workflow."
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
                incident.resolved_at = datetime.utcnow()
                plan.human_intervention_required = False
"""

if old_skip.strip() in content:
    content = content.replace(old_skip.strip(), new_skip.strip())
if old_skip2.strip() in content:
    content = content.replace(old_skip2.strip(), new_skip2.strip())
if old_restart.strip() in content:
    content = content.replace(old_restart.strip(), new_restart.strip())

with open('backend/app/services/recovery_service.py', 'w') as f:
    f.write(content)
print("Successfully patched other success blocks")
