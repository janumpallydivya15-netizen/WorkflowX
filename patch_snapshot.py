import re
import os

models_path = 'backend/app/models/__init__.py'
with open(models_path, 'r') as f:
    content = f.read()

new_cols = """    error_message = Column(Text, nullable=True)
    result = Column(Text, nullable=True)
    
    # Snapshot fields for accurate history
    reason = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    retry_allowed = Column(Boolean, nullable=True)
    current_retry_count = Column(Integer, nullable=True)
    max_retries = Column(Integer, nullable=True)
    remaining_retries = Column(Integer, nullable=True)
    recommended_delay_seconds = Column(Integer, nullable=True)"""

content = content.replace("    error_message = Column(Text, nullable=True)\n    result = Column(Text, nullable=True)", new_cols)

with open(models_path, 'w') as f:
    f.write(content)

service_path = 'backend/app/services/recovery_service.py'
with open(service_path, 'r') as f:
    content = f.read()

# 1. Update execute_recovery_plan to save snapshot fields to attempt
old_attempt_init = """    attempt = RecoveryAttempt(
        recovery_plan_id=plan.id,
        incident_id=incident.id,
        strategy=plan.strategy,
        attempt_number=attempt_number,
        status="RUNNING",
        started_at=datetime.utcnow()
    )"""

new_attempt_init = """    attempt = RecoveryAttempt(
        recovery_plan_id=plan.id,
        incident_id=incident.id,
        strategy=plan.strategy,
        attempt_number=attempt_number,
        status="RUNNING",
        started_at=datetime.utcnow(),
        reason=plan.reason,
        confidence=plan.confidence,
        retry_allowed=plan.retry_allowed,
        current_retry_count=plan.current_retry_count,
        max_retries=plan.max_retries,
        remaining_retries=plan.remaining_retries,
        recommended_delay_seconds=plan.recommended_delay_seconds
    )"""
content = content.replace(old_attempt_init, new_attempt_init)

# 2. Update get_all_recovery_history to read from attempt instead of plan
old_history = """            "failure_type": incident.error_code if incident else "Unknown",
            "original_error": incident.error_message if incident else "Unknown",
            "reason": plan.reason if plan else "",
            "confidence": plan.confidence if plan else 0.0,
            "retry_allowed": plan.retry_allowed if plan else False,
            "current_retry_count": plan.current_retry_count if plan else 0,
            "max_retries": plan.max_retries if plan else 0,
            "remaining_retries": plan.remaining_retries if plan else 0,
            "plan_status": plan.status if plan else ""
        })"""

new_history = """            "failure_type": incident.error_code if incident else "Unknown",
            "original_error": incident.error_message if incident else "Unknown",
            "reason": attempt.reason if attempt.reason is not None else (plan.reason if plan else ""),
            "confidence": attempt.confidence if attempt.confidence is not None else (plan.confidence if plan else 0.0),
            "retry_allowed": attempt.retry_allowed if attempt.retry_allowed is not None else (plan.retry_allowed if plan else False),
            "current_retry_count": attempt.current_retry_count if attempt.current_retry_count is not None else (plan.current_retry_count if plan else 0),
            "max_retries": attempt.max_retries if attempt.max_retries is not None else (plan.max_retries if plan else 0),
            "remaining_retries": attempt.remaining_retries if attempt.remaining_retries is not None else (plan.remaining_retries if plan else 0),
            "recommended_delay_seconds": attempt.recommended_delay_seconds if attempt.recommended_delay_seconds is not None else (plan.recommended_delay_seconds if plan else 0),
            "plan_status": plan.status if plan else ""
        })"""
content = content.replace(old_history, new_history)

with open(service_path, 'w') as f:
    f.write(content)
print("Updated models and history")
