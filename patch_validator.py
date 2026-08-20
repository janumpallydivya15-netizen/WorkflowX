import re

with open('backend/app/models/__init__.py', 'r') as f:
    content = f.read()

content = content.replace("if max_retries < 0:", "if max_retries is not None and max_retries < 0:")

with open('backend/app/models/__init__.py', 'w') as f:
    f.write(content)
