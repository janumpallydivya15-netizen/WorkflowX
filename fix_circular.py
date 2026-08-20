import re

with open('backend/app/services/incident_service.py', 'r') as f:
    content = f.read()

content = content.replace("from .recovery_engine import AutonomousRecoveryEngine\n", "")

old_classify = """    @staticmethod
    def _classify_failure(error_code: str) -> str:
        return AutonomousRecoveryEngine._classify_error(error_code)"""

new_classify = """    @staticmethod
    def _classify_failure(error_code: str) -> str:
        from .recovery_engine import AutonomousRecoveryEngine
        return AutonomousRecoveryEngine._classify_error(error_code)"""

content = content.replace(old_classify, new_classify)

with open('backend/app/services/incident_service.py', 'w') as f:
    f.write(content)
print("Successfully fixed circular import")
