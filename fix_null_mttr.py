import re

with open('backend/app/services/dashboard_service.py', 'r') as f:
    content = f.read()

content = content.replace("mttr_seconds = 0", "mttr_seconds = None")
content = content.replace("wf_mttr = 0", "wf_mttr = None")

with open('backend/app/services/dashboard_service.py', 'w') as f:
    f.write(content)

# Update Dashboard.jsx to check for null
with open('frontend/src/pages/Dashboard.jsx', 'r') as f:
    dashboard_content = f.read()

dashboard_content = dashboard_content.replace(
    "{incidents.mttr > 0 ? incidents.mttr.toFixed(1) + 's' : 'N/A'}",
    "{incidents.mttr !== null && incidents.mttr !== undefined ? incidents.mttr.toFixed(1) + 's' : 'N/A'}"
)

dashboard_content = dashboard_content.replace(
    "{wh.average_recovery_time > 0 ? wh.average_recovery_time.toFixed(1) + 's' : 'N/A'}",
    "{wh.average_recovery_time !== null && wh.average_recovery_time !== undefined ? wh.average_recovery_time.toFixed(1) + 's' : 'N/A'}"
)

with open('frontend/src/pages/Dashboard.jsx', 'w') as f:
    f.write(dashboard_content)

print("Successfully fixed null checks")
