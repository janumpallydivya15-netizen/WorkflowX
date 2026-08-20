import re

with open('backend/app/services/recovery_engine.py', 'r') as f:
    content = f.read()

old_attempt = """                  attempt = RecoveryAttempt(
                      recovery_plan_id=plan.id,
                      incident_id=incident.id,
                      strategy="ESCALATE",
                      attempt_number=current_retries + 1,
                      status="ESCALATED",
                      started_at=datetime.utcnow(),
                      completed_at=datetime.utcnow(),
                      result="Automatic recovery failed after maximum retry attempts. Human intervention is required." if current_retries >= effective_max_retries else "Failure type is not automatically recoverable. Human intervention is required.",
                      error_code="ESCALATION_TRIGGERED"
                  )"""

new_attempt = """                  attempt = RecoveryAttempt(
                      recovery_plan_id=plan.id,
                      incident_id=incident.id,
                      strategy="ESCALATE",
                      attempt_number=current_retries + 1,
                      status="ESCALATED",
                      started_at=datetime.utcnow(),
                      completed_at=datetime.utcnow(),
                      result="Automatic recovery failed after maximum retry attempts. Human intervention is required." if current_retries >= effective_max_retries else "Failure type is not automatically recoverable. Human intervention is required.",
                      error_code="ESCALATION_TRIGGERED",
                      reason=plan.reason,
                      confidence=plan.confidence,
                      retry_allowed=plan.retry_allowed,
                      current_retry_count=plan.current_retry_count,
                      max_retries=plan.max_retries,
                      remaining_retries=plan.remaining_retries,
                      recommended_delay_seconds=plan.recommended_delay_seconds
                  )"""
content = content.replace(old_attempt, new_attempt)

with open('backend/app/services/recovery_engine.py', 'w') as f:
    f.write(content)
print("Engine patched")
