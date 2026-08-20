import re

with open('frontend/src/App.jsx', 'r') as f:
    content = f.read()

if "currentView === 'audit-logs'" not in content.split("content-area")[1]:
    content = content.replace(
        "{currentView === 'recovery-history' && <RecoveryHistoryPage />}\n          {currentView === 'settings' && <p>Settings module coming soon.</p>}",
        "{currentView === 'recovery-history' && <RecoveryHistoryPage />}\n          {currentView === 'audit-logs' && <AuditLogsPage />}\n          {currentView === 'settings' && <p>Settings module coming soon.</p>}"
    )
    with open('frontend/src/App.jsx', 'w') as f:
        f.write(content)
    print("Fixed App.jsx for audit-logs")
else:
    print("Already fixed App.jsx")
