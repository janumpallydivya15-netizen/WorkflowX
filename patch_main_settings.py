import re

with open('backend/app/main.py', 'r') as f:
    content = f.read()

if "from .routers import" in content:
    content = content.replace(
        "from .routers import workflows, executions, incidents, recovery, database, dashboard, audit",
        "from .routers import workflows, executions, incidents, recovery, database, dashboard, audit, settings"
    )

if 'app.include_router(audit.router, prefix="/api/audit", tags=["audit"])' in content:
    content = content.replace(
        'app.include_router(audit.router, prefix="/api/audit", tags=["audit"])',
        'app.include_router(audit.router, prefix="/api/audit", tags=["audit"])\napp.include_router(settings.router, prefix="/api/settings", tags=["settings"])'
    )

with open('backend/app/main.py', 'w') as f:
    f.write(content)
print("Successfully patched main.py")
