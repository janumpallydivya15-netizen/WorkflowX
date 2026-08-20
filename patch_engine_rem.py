import re

with open('backend/app/services/recovery_engine.py', 'r') as f:
    content = f.read()

content = content.replace("plan.remaining_retries = max(0, max_retries - current_retries)", "plan.remaining_retries = max(0, effective_max_retries - current_retries)")

with open('backend/app/services/recovery_engine.py', 'w') as f:
    f.write(content)
print("Patched remaining_retries")
