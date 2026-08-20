import re

with open('backend/app/services/recovery_engine.py', 'r') as f:
    content = f.read()

import_statement = "from .settings_service import SettingsService\n"
if "SettingsService" not in content:
    content = content.replace("from .audit_service import AuditService", "from .audit_service import AuditService\n" + import_statement)

old_select_sig = """    @staticmethod
    def _select_strategy(failure_type: str, retry_count: int, max_retries: int):"""
new_select_sig = """    @staticmethod
    def _select_strategy(failure_type: str, retry_count: int, max_retries: int, settings):"""

if "def _select_strategy(failure_type: str, retry_count: int, max_retries: int, settings):" not in content:
    content = content.replace(old_select_sig, new_select_sig)

old_escalate_logic = """        if failure_type in escalate_types:
            return {
                "strategy": "ESCALATE","""
new_escalate_logic = """        if not settings.auto_recovery_enabled:
            return {
                "strategy": "ESCALATE",
                "reason": "Automatic recovery is globally disabled.",
                "confidence": 1.0,
                "retry_allowed": False,
                "recommended_delay": 0,
                "human_intervention_required": True
            }

        if failure_type in escalate_types:
            return {
                "strategy": "ESCALATE","""
if "settings.auto_recovery_enabled" not in content:
    content = content.replace(old_escalate_logic, new_escalate_logic)

old_delay = """            else:
                base_delay = 5
                delay = base_delay * (2 ** retry_count)"""
new_delay = """            else:
                base_delay = settings.initial_delay_seconds
                delay = base_delay * (2 ** retry_count)
                if delay > settings.max_backoff_delay_seconds:
                    delay = settings.max_backoff_delay_seconds"""
if "settings.initial_delay_seconds" not in content:
    content = content.replace(old_delay, new_delay)

# Update caller
old_call = """            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, max_retries)"""
new_call = """            settings = SettingsService.get_settings(db)
            # Use global max retries if the workflow allows it or if it overrides the default?
            # Wait, if workflow.max_retries is null or we want global fallback:
            # Let's use the smaller or strictly workflow overriding.
            # Usually workflow.max_retries overrides global.
            effective_max_retries = workflow.max_retries if workflow.max_retries is not None else settings.max_retries
            if not settings.retry_enabled:
                effective_max_retries = 0

            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, effective_max_retries, settings)"""

if "effective_max_retries =" not in content:
    content = content.replace(old_call, new_call)

with open('backend/app/services/recovery_engine.py', 'w') as f:
    f.write(content)
print("Successfully patched recovery_engine.py with settings")
