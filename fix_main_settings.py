import re

with open('backend/app/main.py', 'r') as f:
    content = f.read()

content = content.replace("from .routers import workflows, executions, incidents, recovery, database, dashboard, audit, settings", "from .routers import workflows, executions, incidents, recovery, database, dashboard, audit\nfrom .routers import settings as settings_router")

content = content.replace("app.include_router(settings.router, prefix=\"/api/settings\", tags=[\"settings\"])", "app.include_router(settings_router.router, prefix=\"/api/settings\", tags=[\"settings\"])")

with open('backend/app/main.py', 'w') as f:
    f.write(content)
print("Fixed main.py")
