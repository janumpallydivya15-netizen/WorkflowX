import re

# We will patch both recovery_engine.py and recovery_service.py to share a single configuration source and unify decision making.

with open('backend/app/services/recovery_engine.py', 'r') as f:
    engine_content = f.read()

# Refactor the AutonomousRecoveryEngine to export get_effective_config
old_select = """    def _select_strategy(failure_type: str, retry_count: int, max_retries: int, settings, workflow=None):"""

new_select = """    @staticmethod
    def get_effective_config(db, workflow_id: int):
        from .settings_service import SettingsService
        from ..models import Workflow
        settings = SettingsService.get_settings(db)
        workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        
        auto_recovery = settings.auto_recovery_enabled
        if workflow and workflow.auto_recovery_enabled is not None:
            auto_recovery = workflow.auto_recovery_enabled
            
        effective_max_retries = workflow.max_retries if workflow and workflow.max_retries is not None else settings.max_retries
        if not settings.retry_enabled:
            effective_max_retries = 0
            
        return {
            "auto_recovery_enabled": auto_recovery,
            "retry_enabled": settings.retry_enabled,
            "max_retries": effective_max_retries,
            "initial_delay_seconds": settings.initial_delay_seconds,
            "max_backoff_delay_seconds": settings.max_backoff_delay_seconds,
            "backoff_strategy": settings.backoff_strategy,
            "workflow": workflow
        }

    @staticmethod
    def _select_strategy(failure_type: str, retry_count: int, config: dict):
"""

engine_content = engine_content.replace(old_select, new_select)

# Replace settings references in _select_strategy
old_logic = """        auto_recovery = settings.auto_recovery_enabled
        if workflow and workflow.auto_recovery_enabled is not None:
            auto_recovery = workflow.auto_recovery_enabled
            
        if not auto_recovery:
            reason = "Automatic recovery is globally disabled." if (not workflow or workflow.auto_recovery_enabled is None) else "Automatic recovery is disabled for this workflow.""""

new_logic = """        auto_recovery = config["auto_recovery_enabled"]
        workflow = config["workflow"]
        max_retries = config["max_retries"]
        
        if not auto_recovery:
            reason = "Automatic recovery is globally disabled." if (not workflow or workflow.auto_recovery_enabled is None) else "Automatic recovery is disabled for this workflow.""""

engine_content = engine_content.replace(old_logic, new_logic)

# Replace delay logic
old_delay = """                base_delay = settings.initial_delay_seconds
                delay = base_delay * (2 ** retry_count)
                if delay > settings.max_backoff_delay_seconds:
                    delay = settings.max_backoff_delay_seconds"""

new_delay = """                base_delay = config["initial_delay_seconds"]
                delay = base_delay * (2 ** retry_count)
                if delay > config["max_backoff_delay_seconds"]:
                    delay = config["max_backoff_delay_seconds"]"""

engine_content = engine_content.replace(old_delay, new_delay)

# Update process_failure_async
old_process_call = """            settings = SettingsService.get_settings(db)
            # Use global max retries if the workflow allows it or if it overrides the default?
            # Wait, if workflow.max_retries is null or we want global fallback:
            # Let's use the smaller or strictly workflow overriding.
            # Usually workflow.max_retries overrides global.
            effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
            if not settings.retry_enabled:
                effective_max_retries = 0

            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, effective_max_retries, settings, workflow)"""

new_process_call = """            config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
            effective_max_retries = config["max_retries"]
            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, config)"""

engine_content = engine_content.replace(old_process_call, new_process_call)

with open('backend/app/services/recovery_engine.py', 'w') as f:
    f.write(engine_content)


with open('backend/app/services/recovery_service.py', 'r') as f:
    service_content = f.read()

# Update generate_recovery_plan
old_gen_call = """    settings = SettingsService.get_settings(db)
    effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
    if not settings.retry_enabled:
        effective_max_retries = 0
        
    from .incident_service import IncidentService
    f_type = IncidentService._classify_failure(incident.error_code)
    
    strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, effective_max_retries, settings, workflow)"""

new_gen_call = """    config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
    effective_max_retries = config["max_retries"]
        
    from .incident_service import IncidentService
    f_type = IncidentService._classify_failure(incident.error_code)
    
    strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, config)"""

service_content = service_content.replace(old_gen_call, new_gen_call)

# Update execute_recovery_plan counters
old_exec_1 = """                settings = SettingsService.get_settings(db)
                effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
                if not settings.retry_enabled:
                    effective_max_retries = 0
                plan.remaining_retries = max(0, effective_max_retries - current_retries)"""

new_exec_1 = """                config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
                plan.remaining_retries = max(0, config["max_retries"] - current_retries)"""

service_content = service_content.replace(old_exec_1, new_exec_1)

with open('backend/app/services/recovery_service.py', 'w') as f:
    f.write(service_content)

print("Backend patched")
