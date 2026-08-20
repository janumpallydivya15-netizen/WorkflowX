import re
with open('backend/app/services/recovery_service.py', 'r') as f:
    c = f.read()

pattern = r"settings = SettingsService\.get_settings\(db\)\s*effective_max_retries = workflow\.max_retries if workflow\.max_retries is not None else settings\.max_retries\s*if not settings\.retry_enabled:\s*effective_max_retries = 0\s*plan\.remaining_retries = max\(0, effective_max_retries - current_retries\)"

new_code = """from .recovery_engine import AutonomousRecoveryEngine
                config = AutonomousRecoveryEngine.get_effective_config(db, workflow.id)
                plan.remaining_retries = max(0, config["max_retries"] - current_retries)"""

c = re.sub(pattern, new_code, c)

with open('backend/app/services/recovery_service.py', 'w') as f:
    f.write(c)

print("SettingsService removed!")
