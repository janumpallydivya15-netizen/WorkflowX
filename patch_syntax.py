import re

with open('backend/app/schemas/workflow.py', 'r') as f:
    content = f.read()

content = content.replace("max_retries: Optional[int] = None = 3", "max_retries: Optional[int] = None")

with open('backend/app/schemas/workflow.py', 'w') as f:
    f.write(content)
