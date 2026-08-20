import os
frontend_path = 'frontend/src/pages/RecoveryHistory.jsx'
with open(frontend_path, 'r') as f:
    content = f.read()

# Replace hardcoded delay calculation with exact value
content = content.replace(
    "<div><strong>Recommended Delay:</strong> {a.attempt_number > 1 ? 5 * (2**(a.attempt_number - 1)) : 5} seconds</div>",
    "<div><strong>Recommended Delay:</strong> {a.recommended_delay_seconds || 0} seconds</div>"
)

# And if there are any other hardcoded delays, we catch them (e.g. initial delay 5 vs setting)
content = content.replace(
    "<div><strong>Recommended Delay:</strong> {a.attempt_number > 1 ? 5 * (2**(a.attempt_number - 1)) : 5} seconds</div>",
    "<div><strong>Recommended Delay:</strong> {a.recommended_delay_seconds || 0} seconds</div>"
)

with open(frontend_path, 'w') as f:
    f.write(content)
print("Frontend patched")
