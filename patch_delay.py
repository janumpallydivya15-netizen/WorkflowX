import re

with open('backend/app/services/recovery_service.py', 'r') as f:
    c = f.read()

c = c.replace(
    'time.sleep(min(plan.recommended_delay_seconds, 10))  # Cap for test safety',
    'time.sleep(plan.recommended_delay_seconds)'
)

with open('backend/app/services/recovery_service.py', 'w') as f:
    f.write(c)
print("Removed artificial test cap")
