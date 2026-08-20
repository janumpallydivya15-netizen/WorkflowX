import re

with open('backend/app/models/__init__.py', 'r') as f:
    content = f.read()

if "from .settings import SystemSettings" not in content:
    content += "\nfrom .settings import SystemSettings\n"
    with open('backend/app/models/__init__.py', 'w') as f:
        f.write(content)
    print("Added SystemSettings to __init__.py")
else:
    print("Already added")
