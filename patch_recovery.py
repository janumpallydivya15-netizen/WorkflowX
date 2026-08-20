import re

# PATCH recovery_engine.py
with open('backend/app/services/recovery_engine.py', 'r') as f:
    content = f.read()

# 1. Update _select_strategy signature and logic
old_def = """    def _select_strategy(failure_type: str, retry_count: int, max_retries: int, settings):"""
new_def = """    def _select_strategy(failure_type: str, retry_count: int, max_retries: int, settings, workflow=None):"""
content = content.replace(old_def, new_def)

old_logic = """        if not settings.auto_recovery_enabled:
            return {
                "strategy": "ESCALATE",
                "reason": "Automatic recovery is globally disabled.",
                "confidence": 1.0,
                "retry_allowed": False,
                "recommended_delay": 0,
                "human_intervention_required": True
            }"""

new_logic = """        auto_recovery = settings.auto_recovery_enabled
        if workflow and workflow.auto_recovery_enabled is not None:
            auto_recovery = workflow.auto_recovery_enabled
            
        if not auto_recovery:
            reason = "Automatic recovery is globally disabled." if (not workflow or workflow.auto_recovery_enabled is None) else "Automatic recovery is disabled for this workflow."
            return {
                "strategy": "ESCALATE",
                "reason": reason,
                "confidence": 1.0,
                "retry_allowed": False,
                "recommended_delay": 0,
                "human_intervention_required": True
            }"""
content = content.replace(old_logic, new_logic)

# 2. Update calls to _select_strategy in process_failure_async
old_call = """            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, effective_max_retries, settings)"""
new_call = """            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, effective_max_retries, settings, workflow)"""
content = content.replace(old_call, new_call)

with open('backend/app/services/recovery_engine.py', 'w') as f:
    f.write(content)


# PATCH recovery_service.py
with open('backend/app/services/recovery_service.py', 'r') as f:
    content = f.read()

# 1. Update call to _select_strategy
old_call_srv = """strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, effective_max_retries, settings)"""
new_call_srv = """strategy_data = AutonomousRecoveryEngine._select_strategy(f_type, current_retry_count, effective_max_retries, settings, workflow)"""
content = content.replace(old_call_srv, new_call_srv)

# 2. Fix remaining_retries in execute_recovery_plan
old_exec_retries = """plan.remaining_retries = max(0, workflow.max_retries - current_retries)"""
new_exec_retries = """
                settings = SettingsService.get_settings(db)
                effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
                if not settings.retry_enabled:
                    effective_max_retries = 0
                plan.remaining_retries = max(0, effective_max_retries - current_retries)"""
content = content.replace(old_exec_retries, new_exec_retries)

with open('backend/app/services/recovery_service.py', 'w') as f:
    f.write(content)

print("Patched!")
