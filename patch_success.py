with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

import re

# Update SUCCESS block as well
old_success_block = """            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after retry."
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
"""

new_success_block = """            if retry_exec.status == "SUCCESS":
                attempt.status = "SUCCESS"
                attempt.result = "Recovery succeeded after retry."
                
                current_retries = db.query(RecoveryAttempt).filter(
                    RecoveryAttempt.incident_id == incident.id,
                    RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
                ).count()
                plan.current_retry_count = current_retries
                plan.remaining_retries = max(0, workflow.max_retries - current_retries)
                
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
"""

if old_success_block.strip() in content:
    content = content.replace(old_success_block.strip(), new_success_block.strip())
    with open('backend/app/services/recovery_service.py', 'w') as f:
        f.write(content)
    print('Successfully patched success block')
else:
    print('Failed to patch success block')
