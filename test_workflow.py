import urllib.request
import json
import time

def put(url, data=None):
    req = urllib.request.Request(url, method='PUT', data=json.dumps(data).encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def post(url, data=None):
    req = urllib.request.Request(url, method='POST', data=json.dumps(data).encode('utf-8') if data else b"{}")
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get(url):
    req = urllib.request.Request(url)
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

# Set global max_retries to 5
put('http://localhost:8000/api/settings', {"max_retries": 5})

# Set workflow max_retries to null (so it inherits)
put('http://localhost:8000/api/workflows/1', {"max_retries": None})

# Execute new failure
post('http://localhost:8000/api/executions', {"workflow_id": 1})
time.sleep(2)

# Get latest plan
incidents = get('http://localhost:8000/api/incidents')
latest_incident_id = incidents[0]['id']

plan = get(f'http://localhost:8000/api/recovery/plan/{latest_incident_id}')
print(json.dumps(plan, indent=2))
