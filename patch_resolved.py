import re

with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

old_success_block = """                plan.current_retry_count = current_retries
                plan.remaining_retries = max(0, workflow.max_retries - current_retries)
                
                plan.status = "EXECUTED"
                incident.status = "RECOVERED"
"""

new_success_block = """                plan.current_retry_count = current_retries
                plan.remaining_retries = max(0, workflow.max_retries - current_retries)
                
                plan.status = "EXECUTED"
                plan.human_intervention_required = False
                incident.status = "RECOVERED"
                incident.resolved_at = datetime.utcnow()
"""

if old_success_block.strip() in content:
    content = content.replace(old_success_block.strip(), new_success_block.strip())
    with open('backend/app/services/recovery_service.py', 'w') as f:
        f.write(content)
    print("Successfully patched final state updates in recovery_service.py")
else:
    print("Failed to patch")
