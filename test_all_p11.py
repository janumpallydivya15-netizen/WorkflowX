import urllib.request
import json
import time
import sqlite3

def post(url, data=None):
    req = urllib.request.Request(url, method='POST', data=json.dumps(data).encode('utf-8') if data else b"{}")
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

print("--- TEST 1: API_503 (Recovery) ---")
update_step(1, "FAILURE", error_code="API_503", error_msg="Service unavailable")
exec1 = post('http://localhost:8000/api/executions', {"workflow_id": 1})
time.sleep(2) # let it start recovery loop
update_step(1, "SUCCESS") # flip so it recovers on retry 1
time.sleep(10) # Wait for retry 1 (5s) to finish

print("--- TEST 2: AUTH_401 (Escalate) ---")
update_step(1, "FAILURE", error_code="AUTH_401", error_msg="Unauthorized")
exec2 = post('http://localhost:8000/api/executions', {"workflow_id": 1})
time.sleep(5) # wait for immediate escalate

print("--- TEST 3: MAX_RETRIES (Escalate) ---")
update_step(1, "FAILURE", error_code="API_503", error_msg="Service unavailable")
exec3 = post('http://localhost:8000/api/executions', {"workflow_id": 1})
time.sleep(2) # Just let it run in background

print("--- TEST 4: SUCCESSFUL WORKFLOW ---")
update_step(1, "SUCCESS")
exec4 = post('http://localhost:8000/api/executions', {"workflow_id": 1})
time.sleep(2)

print("\n--- AUDIT EVENTS DUMP ---")
events = get('http://localhost:8000/api/audit')
for e in events[:15]:
    print(f"{e['timestamp']} | {e['event_type']} | {e['message']}")

