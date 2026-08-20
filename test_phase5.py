import urllib.request, json
from pprint import pprint

def req(url, method='GET', data=None):
    headers = {'Content-Type': 'application/json'}
    body = json.dumps(data).encode('utf-8') if data else None
    request = urllib.request.Request(f'http://localhost:8000/api{url}', data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request) as f:
            return json.loads(f.read().decode('utf-8'))
    except Exception as e:
        return {'error': str(e)}

# 1. Create Workflow
w = req('/workflows', method='POST', data={'name': 'Incident Workflow', 'criticality': 'CRITICAL'})
if 'error' in w:
    print(w)
    exit(1)
wid = w['id']
print(f"Workflow ID: {wid}")

# 2. Add Steps
req(f'/workflows/{wid}/steps', method='POST', data={
    'name': 'Step 1',
    'step_order': 1,
    'step_type': 'SIMULATED',
    'configuration': {'simulated_result': 'FAILURE', 'error_code': 'API_503', 'error_message': 'Service unavailable'}
})

# Enable Step
req(f'/workflows/{wid}/steps/1', method='PUT', data={'is_enabled': True})
req(f'/workflows/{wid}/status', method='PATCH', data={'status': 'ACTIVE'})

# 3. Execute
ex = req('/executions', method='POST', data={'workflow_id': wid})
eid = ex['id']
print(f"Execution ID: {eid}, Status: {ex['status']}")

# 4. Analyze
inc = req(f'/incidents/analyze/{eid}', method='POST')
pprint(inc)
