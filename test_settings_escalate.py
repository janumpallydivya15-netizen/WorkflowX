import urllib.request
import json
import time
import sqlite3

def post(url, data=None):
    req = urllib.request.Request(url, method='POST', data=json.dumps(data).encode('utf-8') if data else b"{}")
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def put(url, data):
    req = urllib.request.Request(url, method='PUT', data=json.dumps(data).encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get(url):
    req = urllib.request.Request(url)
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def update_step(workflow_id, result, delay=0, error_code=None, error_msg=None):
    conn = sqlite3.connect('backend/workflowx.db')
    cur = conn.cursor()
    config = {"simulated_result": result, "simulated_delay": delay}
    if error_code: config["error_code"] = error_code
    if error_msg: config["error_message"] = error_msg
    cur.execute("UPDATE workflow_steps SET configuration = ? WHERE workflow_id = ?", (json.dumps(config), workflow_id))
    conn.commit()
    conn.close()

print("--- Disabling Global Auto Recovery ---")
put('http://localhost:8000/api/settings', {"auto_recovery_enabled": False})

print("--- Triggering API_503 ---")
update_step(1, "FAILURE", error_code="API_503", error_msg="Service unavailable")
exec_data = post('http://localhost:8000/api/executions', {"workflow_id": 1})
time.sleep(2) # let it escalate

print("\n--- AUDIT EVENTS DUMP ---")
events = get('http://localhost:8000/api/audit')
for e in events[:5]:
    print(f"{e['timestamp']} | {e['event_type']} | {e['message']}")

print("--- Resetting Settings ---")
post('http://localhost:8000/api/settings/reset')
