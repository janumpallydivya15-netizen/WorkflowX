import re

with open('backend/app/main.py', 'r') as f:
    content = f.read()

if "from .routers import" in content:
    content = content.replace(
        "from .routers import workflows, executions, incidents, recovery, database, dashboard",
        "from .routers import workflows, executions, incidents, recovery, database, dashboard, audit"
    )

if 'app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])' in content:
    content = content.replace(
        'app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])',
        'app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])\napp.include_router(audit.router, prefix="/api/audit", tags=["audit"])'
    )

with open('backend/app/main.py', 'w') as f:
    f.write(content)
print("Successfully patched main.py")
