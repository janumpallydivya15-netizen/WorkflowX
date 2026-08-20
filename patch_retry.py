with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

old_block = """            else:
                attempt.status = "FAILED"
                attempt.error_code = "RETRY_FAILED"
                attempt.error_message = retry_exec.error_message
                attempt.result = "Recovery retry failed."
                plan.status = "FAILED"
                
                # If retries exhausted after this attempt, escalate
                current_retries = db.query(RecoveryAttempt).filter(
                    RecoveryAttempt.incident_id == incident.id,
                    RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
                ).count()
                
                if current_retries >= workflow.max_retries:
                    incident.status = "ESCALATED"
"""

new_block = """            else:
                attempt.status = "FAILED"
                attempt.error_code = "RETRY_FAILED"
                attempt.error_message = retry_exec.error_message
                attempt.result = "Recovery retry failed."
                
                # Update retry counters
                current_retries = db.query(RecoveryAttempt).filter(
                    RecoveryAttempt.incident_id == incident.id,
                    RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
                ).count()
                
                plan.current_retry_count = current_retries
                plan.remaining_retries = max(0, workflow.max_retries - current_retries)
                
                if plan.remaining_retries > 0:
                    plan.status = "PROPOSED"
                    incident.status = "OPEN"
                else:
                    plan.status = "FAILED"
                    incident.status = "ESCALATED"
"""

if old_block.strip() in content:
    content = content.replace(old_block.strip(), new_block.strip())
    with open('backend/app/services/recovery_service.py', 'w') as f:
        f.write(content)
    print('Successfully patched recovery_service.py')
else:
    print('Failed to find the block to patch.')
    # fallback string matching
    import re
    if 'attempt.result = "Recovery retry failed."' in content:
        print('Found partial match, attempting regex replacement.')
