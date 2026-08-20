import urllib.request
import json
import time

def post(url):
    req = urllib.request.Request(url, method='POST')
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

def get(url):
    req = urllib.request.Request(url)
    return json.loads(urllib.request.urlopen(req).read().decode('utf-8'))

# 1. Look for an incident that has a plan
incidents = get('http://localhost:8000/api/incidents')
for inc in incidents:
    print(f"Incident {inc['id']}: status={inc['status']}")

# Incident 10 is OPEN. Let's make its step succeed.
print("Making incident 10 step succeed...")
import sqlite3
conn = sqlite3.connect('backend/workflowx.db')
cur = conn.cursor()
cur.execute('SELECT workflow_id, failed_step FROM incidents WHERE id = 10')
wf_id, step_name = cur.fetchone()
config = json.dumps({"simulated_result": "SUCCESS", "simulated_delay": 0})
cur.execute('UPDATE workflow_steps SET configuration = ? WHERE workflow_id = ? AND name = ?', (config, wf_id, step_name))
conn.commit()
conn.close()

# Generate plan
print("Generating plan for incident 10...")
plan = post('http://localhost:8000/api/recovery/plan/10')
print("Plan:", plan)

# Execute plan
print(f"Executing plan {plan['id']}...")
attempt = post(f'http://localhost:8000/api/recovery/execute/{plan["id"]}')
print("Attempt:", attempt)

# Check incident
inc = get('http://localhost:8000/api/incidents/10')
print(f"Incident 10 status after execution: {inc['status']}")
