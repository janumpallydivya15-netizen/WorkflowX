import urllib.request
import json
import time

def post(url):
    req = urllib.request.Request(url, method='POST')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get(url):
    req = urllib.request.Request(url)
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

# Incident 1
inc = get('http://localhost:8000/api/incidents/1')
print(f"Incident 1 status: {inc['status']}")

# Make step succeed
import sqlite3
conn = sqlite3.connect('backend/workflowx.db')
cur = conn.cursor()
cur.execute('SELECT workflow_id, failed_step FROM incidents WHERE id = 1')
wf_id, step_name = cur.fetchone()
config = json.dumps({"simulated_result": "SUCCESS", "simulated_delay": 0})
cur.execute('UPDATE workflow_steps SET configuration = ? WHERE workflow_id = ? AND name = ?', (config, wf_id, step_name))
conn.commit()
conn.close()

plan = post('http://localhost:8000/api/recovery/plan/1')
attempt = post(f'http://localhost:8000/api/recovery/execute/{plan["id"]}')

inc2 = get('http://localhost:8000/api/incidents/1')
print(f"Incident 1 status after execution: {inc2['status']}")
