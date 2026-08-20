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

# Setup global settings
settings = {
    "auto_recovery_enabled": False,
    "retry_enabled": True,
    "max_retries": 5,
    "initial_delay_seconds": 5,
    "backoff_strategy": "RETRY_WITH_BACKOFF",
    "max_backoff_delay_seconds": 60
}
put('/settings', settings)

# Trigger execution
post('/executions', {"workflow_id": 1})
time.sleep(2)

# Verify
incidents = get('/incidents')
latest_incident_id = incidents[0]['id']

incident = [i for i in incidents if i['id'] == latest_incident_id][0]
plan = get(f'/recovery/plan/{latest_incident_id}')

print(f"Failure: {incident['error_code']}")
print(f"Strategy: {plan['strategy']}")
print(f"Retry Allowed: {'Yes' if plan['retry_allowed'] else 'No'}")
print(f"Maximum Retries: {plan['max_retries']}")
print(f"Human Intervention Required: {'Yes' if plan['human_intervention_required'] else 'No'}")
print(f"Reason: {plan['reason']}")
