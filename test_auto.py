import urllib.request
import json
import time

def post(url, data=None):
    req = urllib.request.Request(url, method='POST', data=json.dumps(data).encode('utf-8') if data else b"{}")
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get(url):
    req = urllib.request.Request(url)
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

print("Triggering new execution...")
post('http://localhost:8000/api/executions', {"workflow_id": 1})
time.sleep(2)

print("\n--- AUDIT EVENTS DUMP ---")
events = get('http://localhost:8000/api/audit')
for e in events[:5]:
    print(f"{e['timestamp']} | {e['event_type']} | {e['message']}")
