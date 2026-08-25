import re

with open('backend/app/main.py', 'r') as f:
    content = f.read()

import_str = "from .routers import workflows, executions, incidents, recovery, database, dashboard"
new_import_str = "from .routers import workflows, executions, incidents, recovery, database, dashboard, notifications"

router_str = 'app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])'
new_router_str = router_str + '\napp.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])'

content = content.replace(import_str, new_import_str)
content = content.replace(router_str, new_router_str)

with open('backend/app/main.py', 'w') as f:
    f.write(content)
print("Updated main.py")
