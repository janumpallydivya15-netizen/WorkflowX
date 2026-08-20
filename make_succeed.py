import sqlite3
import json

conn = sqlite3.connect('backend/workflowx.db')
cur = conn.cursor()
cur.execute('SELECT workflow_id, failed_step FROM incidents WHERE id = 9')
row = cur.fetchone()
if row:
    wf_id, step_name = row
    print(f'Workflow: {wf_id}, Step: {step_name}')
    config = json.dumps({"simulated_result": "SUCCESS"})
    cur.execute('UPDATE workflow_steps SET configuration = ? WHERE workflow_id = ? AND name = ?', (config, wf_id, step_name))
    conn.commit()
conn.close()
