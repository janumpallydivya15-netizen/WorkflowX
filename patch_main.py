import re

with open('backend/app/main.py', 'r') as f:
    content = f.read()

if "from .routers import" in content:
    content = content.replace(
        "from .routers import workflows, executions, incidents, recovery, database",
        "from .routers import workflows, executions, incidents, recovery, database, dashboard"
    )

if 'app.include_router(database.router, prefix="/api/database", tags=["database"])' in content:
    content = content.replace(
        'app.include_router(database.router, prefix="/api/database", tags=["database"])',
        'app.include_router(database.router, prefix="/api/database", tags=["database"])\napp.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])'
    )

with open('backend/app/main.py', 'w') as f:
    f.write(content)
print("Successfully patched main.py")
