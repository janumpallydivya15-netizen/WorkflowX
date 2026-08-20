import re

with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

# Split the file using '# Calculate retries' and 'return RecoveryPlanCreate('
start_idx = content.find("    # Calculate retries")
end_idx = content.find("    return RecoveryPlanCreate(")

if start_idx != -1 and end_idx != -1:
    new_logic = """    # Calculate retries using AutonomousRecoveryEngine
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
    remaining_retries = max(0, max_retries - current_retry_count)

"""
    content = content[:start_idx] + new_logic + content[end_idx:]
    with open('backend/app/services/recovery_service.py', 'w') as f:
        f.write(content)
    print("Replaced logic!")
else:
    print("Could not find markers")
