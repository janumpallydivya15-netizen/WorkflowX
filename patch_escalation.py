with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

old_block = """                if plan.remaining_retries > 0:
                    plan.status = "PROPOSED"
                    incident.status = "OPEN"
                else:
                    plan.status = "FAILED"
                    incident.status = "ESCALATED"
"""

new_block = """                if plan.remaining_retries > 0:
                    plan.status = "PROPOSED"
                    incident.status = "OPEN"
                else:
                    plan.status = "FAILED"
                    plan.human_intervention_required = True
                    incident.status = "ESCALATED"
"""

if old_block.strip() in content:
    content = content.replace(old_block.strip(), new_block.strip())
    with open('backend/app/services/recovery_service.py', 'w') as f:
        f.write(content)
    print('Successfully patched escalation logic')
else:
    print('Failed to patch escalation logic')
