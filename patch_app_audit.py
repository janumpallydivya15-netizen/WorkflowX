import re

with open('frontend/src/App.jsx', 'r') as f:
    content = f.read()

import_stmt = "import AuditLogsPage from './pages/AuditLogsPage';\n"
if "import AuditLogsPage from" not in content:
    content = content.replace("import RecoveryHistoryPage", import_stmt + "import RecoveryHistoryPage")

old_nav = """          <li><a href="#recovery-history" className={currentView === 'recovery-history' ? 'active' : ''} onClick={(e) => handleNav('recovery-history', e)}>Recovery History</a></li>
          <li><a href="#settings" className={currentView === 'settings' ? 'active' : ''} onClick={(e) => handleNav('settings', e)}>Settings</a></li>"""

new_nav = """          <li><a href="#recovery-history" className={currentView === 'recovery-history' ? 'active' : ''} onClick={(e) => handleNav('recovery-history', e)}>Recovery History</a></li>
          <li><a href="#audit-logs" className={currentView === 'audit-logs' ? 'active' : ''} onClick={(e) => handleNav('audit-logs', e)}>Audit Logs</a></li>
          <li><a href="#settings" className={currentView === 'settings' ? 'active' : ''} onClick={(e) => handleNav('settings', e)}>Settings</a></li>"""

if "Audit Logs" not in content:
    content = content.replace(old_nav, new_nav)

old_view = """          {currentView === 'recovery-history' && <RecoveryHistoryPage />}
          {currentView === 'settings' && <p>Settings module coming soon.</p>}"""

new_view = """          {currentView === 'recovery-history' && <RecoveryHistoryPage />}
          {currentView === 'audit-logs' && <AuditLogsPage />}
          {currentView === 'settings' && <p>Settings module coming soon.</p>}"""

if "AuditLogsPage" not in content:
    content = content.replace(old_view, new_view)

with open('frontend/src/App.jsx', 'w') as f:
    f.write(content)
print("Successfully patched App.jsx for AuditLogs")
