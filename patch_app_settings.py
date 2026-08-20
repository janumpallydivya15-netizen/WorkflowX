import re

with open('frontend/src/App.jsx', 'r') as f:
    content = f.read()

import_stmt = "import SettingsPage from './pages/SettingsPage';\n"
if "import SettingsPage" not in content:
    content = content.replace("import AuditLogsPage", import_stmt + "import AuditLogsPage")

old_view = "{currentView === 'settings' && <p>Settings module coming soon.</p>}"
new_view = "{currentView === 'settings' && <SettingsPage />}"

if "<SettingsPage />" not in content:
    content = content.replace(old_view, new_view)
    with open('frontend/src/App.jsx', 'w') as f:
        f.write(content)
    print("Fixed App.jsx for SettingsPage")
else:
    print("Already fixed")
