import urllib.request, json, time

def req(url, method='GET', data=None):
    headers = {'Content-Type': 'application/json'}
    request = urllib.request.Request(f'http://localhost:8001/api{url}', method=method, headers=headers)
    if data:
        request.data = json.dumps(data).encode()
    try:
        response = urllib.request.urlopen(request)
        return json.loads(response.read()) if response.status != 204 else None
    except Exception as e:
        return {'error': e.read().decode() if hasattr(e, 'read') else str(e)}

workflows = req('/workflows')
if isinstance(workflows, list):
    for w in workflows:
        req(f"/workflows/{w['id']}", method='DELETE')

# Create workflow
w = req('/workflows', method='POST', data={'name': 'Customer Data Pipeline'})
wid = w['id']
print('Workflow:', wid)

# Steps
for step_order, name in [(1, 'Extract Customer Data'), (2, 'Validate Customer Records'), (3, 'Store Customer Data')]:
    req(f"/workflows/{wid}/steps", method='POST', data={'name': name, 'step_order': step_order, 'step_type': 'SIMULATED', 'is_enabled': True})

# Test 1: SUCCESS
print('Test 1: SUCCESS')
res = req('/executions', method='POST', data={'workflow_id': wid})
print(res)

# Test 2: FAILURE
print('Test 2: FAILURE')
steps = req(f"/workflows/{wid}/steps")
step2_id = [s['id'] for s in steps if s['step_order'] == 2][0]
req(f"/workflows/{wid}/steps/{step2_id}", method='PUT', data={'name': 'Validate Customer Records', 'step_order': 2, 'step_type': 'SIMULATED', 'is_enabled': True, 'configuration': {'simulated_result': 'FAILURE', 'simulated_delay': 1, 'error_code': 'API_503', 'error_message': 'External service temporarily unavailable'}})
res = req('/executions', method='POST', data={'workflow_id': wid})
print(res)

# Test 3: TIMEOUT
print('Test 3: TIMEOUT')
req(f"/workflows/{wid}/steps/{step2_id}", method='PUT', data={'name': 'Validate Customer Records', 'step_order': 2, 'step_type': 'SIMULATED', 'is_enabled': True, 'configuration': {'simulated_result': 'TIMEOUT', 'simulated_delay': 1, 'error_code': 'TIMEOUT', 'error_message': 'Step execution timed out'}})
res = req('/executions', method='POST', data={'workflow_id': wid})
print(res)

# Test 4: DISABLED
print('Test 4: DISABLED')
req(f"/workflows/{wid}/steps/{step2_id}", method='PUT', data={'name': 'Validate Customer Records', 'step_order': 2, 'step_type': 'SIMULATED', 'is_enabled': False, 'configuration': {}})
res = req('/executions', method='POST', data={'workflow_id': wid})
print(res)

# Test 5: INACTIVE
print('Test 5: INACTIVE')
req(f"/workflows/{wid}/status", method='PATCH', data={'status': 'PAUSED'})
res = req('/executions', method='POST', data={'workflow_id': wid})
print(res)

# Test 6: NO ENABLED STEPS
print('Test 6: NO ENABLED STEPS')
req(f"/workflows/{wid}/status", method='PATCH', data={'status': 'ACTIVE'})
for s in steps:
    req(f"/workflows/{wid}/steps/{s['id']}", method='PUT', data={'name': s['name'], 'step_order': s['step_order'], 'step_type': 'SIMULATED', 'is_enabled': False, 'configuration': {}})
res = req('/executions', method='POST', data={'workflow_id': wid})
print(res)

# Incident check
# Wait, I didn't create /incidents API yet. The incidents are created in DB.
