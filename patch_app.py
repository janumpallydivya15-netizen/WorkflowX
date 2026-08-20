import re

with open('frontend/src/App.jsx', 'r') as f:
    content = f.read()

import_statement = "import RecoveryHistoryPage from './pages/RecoveryHistory';\n"
if "import RecoveryHistoryPage" not in content:
    content = content.replace("import IncidentsPage from './pages/IncidentsPage';", "import IncidentsPage from './pages/IncidentsPage';\n" + import_statement)

old_line = "{currentView === 'recovery-history' && <p>Recovery History module coming soon.</p>}"
new_line = "{currentView === 'recovery-history' && <RecoveryHistoryPage />}"

if old_line in content:
    content = content.replace(old_line, new_line)
    with open('frontend/src/App.jsx', 'w') as f:
        f.write(content)
    print("Successfully patched App.jsx")
else:
    print("Failed to patch App.jsx")
