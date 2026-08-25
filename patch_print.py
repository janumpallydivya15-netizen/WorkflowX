import re

from backend.app.utils import logger

with open('backend/app/routers/settings.py', 'r') as f:
    content = f.read()

if "print(f'UPDATE DATA: {update_data}')" not in content:
    content = content.replace("update_data = {k: v for k, v in data.dict().items() if v is not None}", "update_data = {k: v for k, v in data.dict().items() if v is not None}\n    print(f'UPDATE DATA: {update_data}')")
    with open('backend/app/routers/settings.py', 'w') as f:
        f.write(content)


