import urllib.request
import json
import time

API_BASE = 'http://localhost:8000/api'

def put(url, data=None):
    req = urllib.request.Request(f"{API_BASE}{url}", method='PUT', data=json.dumps(data).encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def post(url, data=None):
    req = urllib.request.Request(f"{API_BASE}{url}", method='POST', data=json.dumps(data).encode('utf-8') if data else b"{}")
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get(url):
    req = urllib.request.Request(f"{API_BASE}{url}")
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

print("--- Testing AUTO_RECOVERY_ENABLED = TRUE ---")
put('/settings', {"auto_recovery_enabled": True, "max_retries": 5, "retry_enabled": True})
post('/executions', {"workflow_id": 1})
time.sleep(2)
incidents = get('/incidents')
plan = get(f'/recovery/plan/{incidents[0]["id"]}')

assert plan['strategy'] == 'RETRY_WITH_BACKOFF', f"Expected RETRY_WITH_BACKOFF, got {plan['strategy']}"
assert plan['retry_allowed'] == True, "Expected retry_allowed = True"
assert plan['max_retries'] == 5, f"Expected max_retries = 5, got {plan['max_retries']}"
print("Pass: Auto recovery enabled + API_503 -> RETRY_WITH_BACKOFF")
print("Pass: Retry enabled -> retry_allowed = true")
print("Pass: Maximum retries = 5 -> maximum_retries = 5")

print("--- Testing AUTO_RECOVERY_ENABLED = FALSE ---")
put('/settings', {"auto_recovery_enabled": False})
post('/executions', {"workflow_id": 1})
time.sleep(2)
incidents = get('/incidents')
plan = get(f'/recovery/plan/{incidents[0]["id"]}')

assert plan['strategy'] == 'ESCALATE', f"Expected ESCALATE, got {plan['strategy']}"
print("Pass: Auto recovery disabled + API_503 -> ESCALATE")

# Reset
post('/settings/reset')
print("Tests completed successfully.")
