import urllib.request
import json
import time
import sqlite3
import threading

def post(url, data=None):
    req = urllib.request.Request(url, method='POST', data=json.dumps(data).encode('utf-8') if data else b"{}")
    req.add_header('Content-Type', 'application/json')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get(url):
    req = urllib.request.Request(url)
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

print("Ensuring step fails initially...")
conn = sqlite3.connect('backend/workflowx.db')
cur = conn.cursor()
config = json.dumps({"simulated_result": "FAILURE", "simulated_delay": 0, "error_code": "API_503", "error_message": "Service unavailable"})
cur.execute("UPDATE workflow_steps SET configuration = ? WHERE workflow_id = 1", (config,))
conn.commit()

print("Starting execution...")
exec_res = post('http://localhost:8000/api/executions', {"workflow_id": 1})
exec_id = exec_res["id"]
print(f"Execution {exec_id} started.")

# In 2 seconds, flip it to SUCCESS so the first autonomous retry succeeds!
def flip_to_success():
    time.sleep(2)
    print("Flipping simulated_result to SUCCESS for the retry!")
    config_success = json.dumps({"simulated_result": "SUCCESS", "simulated_delay": 0})
    cur2 = sqlite3.connect('backend/workflowx.db').cursor()
    cur2.execute("UPDATE workflow_steps SET configuration = ? WHERE workflow_id = 1", (config_success,))
    cur2.connection.commit()
    cur2.connection.close()

threading.Thread(target=flip_to_success).start()

print("Sleeping for 10 seconds to allow autonomous recovery to succeed...")
time.sleep(10)

print("Fetching incidents...")
incidents = get('http://localhost:8000/api/incidents')
my_inc = [i for i in incidents if i["execution_id"] == exec_id][0]
print(f"Incident {my_inc['id']} Status: {my_inc['status']}")

print("Fetching recovery attempts...")
attempts = get(f'http://localhost:8000/api/recovery/attempts/{my_inc["id"]}')
print(f"Total attempts: {len(attempts)}")
for a in attempts:
    print(f"  Attempt {a['attempt_number']}: {a['strategy']} - {a['status']} - {a['result']}")
