import re

with open('backend/app/services/recovery_engine.py', 'r') as f:
    content = f.read()

# Fix max_retries usage
content = content.replace("max_retries=max_retries,", "max_retries=effective_max_retries,")
content = content.replace("remaining_retries=max(0, max_retries - current_retries)", "remaining_retries=max(0, effective_max_retries - current_retries)")
content = content.replace("plan.max_retries = max_retries", "plan.max_retries = effective_max_retries")
content = content.replace("current_retries >= max_retries", "current_retries >= effective_max_retries")

with open('backend/app/services/recovery_engine.py', 'w') as f:
    f.write(content)

print("Replaced effective_max_retries")
