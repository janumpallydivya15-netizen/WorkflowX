import re

with open('frontend/src/App.jsx', 'r') as f:
    content = f.read()

import_stmt = "import Dashboard from './pages/Dashboard';\n"
if "import Dashboard from" not in content:
    content = content.replace("import IncidentsPage", import_stmt + "import IncidentsPage")

old_line = "{currentView === 'dashboard' && <p>Select a module from the sidebar to begin.</p>}"
new_line = "{currentView === 'dashboard' && <Dashboard />}"

if old_line in content:
    content = content.replace(old_line, new_line)
    with open('frontend/src/App.jsx', 'w') as f:
        f.write(content)
    print("Successfully patched App.jsx")
else:
    print("Failed to patch App.jsx")
