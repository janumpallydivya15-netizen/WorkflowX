import re

with open('backend/app/services/incident_service.py', 'r') as f:
    content = f.read()

import_statement = "from .recovery_engine import AutonomousRecoveryEngine\n"
if "AutonomousRecoveryEngine" not in content:
    content = import_statement + content

old_classify = """    @staticmethod
    def _classify_failure(error_code: str) -> str:
        code = IncidentService._normalize_error_code(error_code)
        
        if code in ["API_500", "API_502", "API_503", "API_504"]:
            return "API_FAILURE"
        elif code in ["TIMEOUT", "STEP_TIMEOUT"]:
            return "TIMEOUT"
        elif code in ["DB_500", "DB_CONNECTION_ERROR", "DATABASE_ERROR"]:
            return "DATABASE_FAILURE"
        elif code in ["VALIDATION_ERROR", "INVALID_INPUT", "VALIDATION_FAILURE"]:
            return "VALIDATION_FAILURE"
        elif code in ["AUTH_401", "AUTH_403", "UNAUTHORIZED", "FORBIDDEN"]:
            return "AUTHENTICATION_FAILURE"
        elif code in ["CONFIG_ERROR", "INVALID_CONFIGURATION", "MISSING_CONFIGURATION"]:
            return "CONFIGURATION_FAILURE"
            
        return "UNKNOWN_FAILURE"
"""

new_classify = """    @staticmethod
    def _classify_failure(error_code: str) -> str:
        return AutonomousRecoveryEngine._classify_error(error_code)
"""

if "AutonomousRecoveryEngine._classify_error" not in content:
    content = content.replace(old_classify, new_classify)
    with open('backend/app/services/incident_service.py', 'w') as f:
        f.write(content)
    print("Successfully patched IncidentService classification")
else:
    print("Already patched")
