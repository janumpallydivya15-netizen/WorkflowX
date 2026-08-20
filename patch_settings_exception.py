import re

with open('backend/app/services/settings_service.py', 'r') as f:
    content = f.read()

import_stmt = "from fastapi import HTTPException\n"
if "from fastapi import HTTPException" not in content:
    content = import_stmt + content

content = content.replace('raise ValueError("Max retries cannot be negative")', 'raise HTTPException(status_code=400, detail="Max retries cannot be negative")')
content = content.replace('raise ValueError("Initial delay cannot be negative")', 'raise HTTPException(status_code=400, detail="Initial delay cannot be negative")')
content = content.replace('raise ValueError("Max backoff delay cannot be negative")', 'raise HTTPException(status_code=400, detail="Max backoff delay cannot be negative")')

with open('backend/app/services/settings_service.py', 'w') as f:
    f.write(content)
print("Patched exceptions to HTTP 400")
