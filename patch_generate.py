import re

with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

# We need to replace the entire calculate retries & decision engine with a call to AutonomousRecoveryEngine
old_logic = """    # Calculate retries
    max_retries = workflow.max_retries
    
    # Check current retry count from recovery attempts
    # For now, counting the number of attempts that actually retried the step.
    # Actually, we can just count all previous recovery attempts for this incident.
    current_retry_count = db.query(RecoveryAttempt).filter(
        RecoveryAttempt.incident_id == incident_id,
        RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
    ).count()
    
    remaining_retries = max(0, max_retries - current_retry_count)
    retry_allowed = remaining_retries > 0
    
    # Calculate delay
    recommended_delay_seconds = 0
    if current_retry_count == 0:
        recommended_delay_seconds = 5
    elif current_retry_count == 1:
        recommended_delay_seconds = 10
    else:
        recommended_delay_seconds = 20

    # Decision Engine
    strategy = RecoveryStrategy.NO_ACTION
    reason = ""
    confidence = 0.0
    human_intervention_required = False
    
    from .incident_service import IncidentService
    f_type = IncidentService._classify_failure(incident.error_code)
    
    if f_type == "API_FAILURE":
        if retry_allowed:
            strategy = RecoveryStrategy.RETRY_WITH_BACKOFF
            reason = "External API failure may be temporary."
            confidence = 0.90
            human_intervention_required = False
        else:
            strategy = RecoveryStrategy.ESCALATE
            reason = "External API failure persisted after maximum retry attempts."
            confidence = 0.95
            human_intervention_required = True
            retry_allowed = False
            
    elif f_type == "TIMEOUT":
        if retry_allowed:
            strategy = RecoveryStrategy.RETRY_WITH_BACKOFF
            reason = "Step timed out and may succeed when retried."
            confidence = 0.85
            human_intervention_required = False
            # Wait, rule: "Recommended Delay: 5 seconds if retry count is 0."
        else:
            strategy = RecoveryStrategy.ESCALATE
            reason = "Step repeatedly timed out and requires investigation."
            confidence = 0.95
            human_intervention_required = True
            retry_allowed = False
            
    elif f_type == "VALIDATION_FAILURE" or f_type == "VALIDATION_ERROR":
        strategy = RecoveryStrategy.NO_ACTION
        reason = "Validation errors are generally not resolved by retrying."
        confidence = 0.90
        human_intervention_required = True
        retry_allowed = False
        
    elif f_type == "AUTHENTICATION_FAILURE":
        strategy = RecoveryStrategy.ESCALATE
        reason = "Authentication failures require human intervention."
        confidence = 1.00
        human_intervention_required = True
        retry_allowed = False
        
    elif f_type == "DATABASE_FAILURE":
        strategy = RecoveryStrategy.ESCALATE
        reason = "Database failures require administrator intervention."
        confidence = 0.95
        human_intervention_required = True
        retry_allowed = False
        
    else:
        # Default fallback
        strategy = RecoveryStrategy.ESCALATE
        reason = "Unknown failure type, escalation recommended."
        confidence = 0.50
        human_intervention_required = True
        retry_allowed = False"""

new_logic = """    # Calculate retries
    current_retry_count = db.query(RecoveryAttempt).filter(
        RecoveryAttempt.incident_id == incident_id,
        RecoveryAttempt.strategy.in_(["RETRY", "RETRY_WITH_BACKOFF"])
    ).count()
    
    from .settings_service import SettingsService
    from .recovery_engine import AutonomousRecoveryEngine
    
    settings = SettingsService.get_settings(db)
    
    effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
    if not settings.retry_enabled:
        effective_max_retries = 0
        
    from .incident_service import IncidentService
    f_type = IncidentService._classify_failure(incident.error_code)
    
    strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, effective_max_retries, settings)
    
    strategy = RecoveryStrategy(strategy_data["strategy"])
    reason = strategy_data["reason"]
    confidence = strategy_data["confidence"]
    human_intervention_required = strategy_data["human_intervention_required"]
    retry_allowed = strategy_data["retry_allowed"]
    recommended_delay_seconds = strategy_data["recommended_delay"]
    max_retries = effective_max_retries
    remaining_retries = max(0, max_retries - current_retry_count)"""

if old_logic in content:
    content = content.replace(old_logic, new_logic)
    with open('backend/app/services/recovery_service.py', 'w') as f:
        f.write(content)
    print("Replaced old logic")
else:
    print("Could not find old logic block")
