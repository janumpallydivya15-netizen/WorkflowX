import re

with open('frontend/src/services/api.js', 'r') as f:
    content = f.read()

if "get: () => fetchApi('/settings')" in content:
    content = content.replace("get: () => fetchApi('/settings')", "get: () => fetchApi('/settings', { headers: { 'Cache-Control': 'no-cache', 'Pragma': 'no-cache' } })")
    with open('frontend/src/services/api.js', 'w') as f:
        f.write(content)
    print("Patched cache-control in api.js")
