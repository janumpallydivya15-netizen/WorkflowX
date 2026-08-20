import re

with open('backend/app/models/__init__.py', 'r') as f:
    content = f.read()

if "from .audit import AuditEvent" not in content:
    content += "\nfrom .audit import AuditEvent\n"
    with open('backend/app/models/__init__.py', 'w') as f:
        f.write(content)
    print("Added AuditEvent to __init__.py")
else:
    print("Already added")
