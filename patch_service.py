import re

with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

old_gen = '''    settings = SettingsService.get_settings(db)
    effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
    if not settings.retry_enabled:
        effective_max_retries = 0
        
    from .incident_service import IncidentService
    f_type = IncidentService._classify_failure(incident.error_code)
    
    strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, effective_max_retries, settings, workflow)'''

new_gen = '''    config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
    effective_max_retries = config["max_retries"]
        
    from .incident_service import IncidentService
    f_type = IncidentService._classify_failure(incident.error_code)
    
    strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, config)'''

content = content.replace(old_gen, new_gen)

# Replace the two places where settings is read inside execute_recovery_plan
old_exec_settings = '''                  settings = SettingsService.get_settings(db)
                  effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
                  if not settings.retry_enabled:
                      effective_max_retries = 0
                  plan.remaining_retries = max(0, effective_max_retries - current_retries)'''

new_exec_settings = '''                  from .recovery_engine import AutonomousRecoveryEngine
                  config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
                  effective_max_retries = config["max_retries"]
                  plan.remaining_retries = max(0, effective_max_retries - current_retries)'''

content = content.replace(old_exec_settings, new_exec_settings)

with open('backend/app/services/recovery_service.py', 'w') as f:
    f.write(content)
print("Service logic patched")
