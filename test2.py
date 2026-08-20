import urllib.request, json
try:
    req = urllib.request.Request('http://localhost:8001/api/workflows', method='POST', headers={'Content-Type': 'application/json'}, data=b'{"name":"Customer Data Pipeline","criticality":"MEDIUM","max_retries":3}')
    res = urllib.request.urlopen(req)
    w = json.loads(res.read())
    wid = w['id']
    print('Created workflow:', wid)
    for step_order, name in [(1, 'Extract Customer Data'), (2, 'Validate Customer Data')]:
        r = urllib.request.Request(f'http://localhost:8001/api/workflows/{wid}/steps', method='POST', headers={'Content-Type': 'application/json'}, data=json.dumps({'name': name, 'step_order': step_order, 'step_type': 'SIMULATED'}).encode())
        print('Step', step_order, urllib.request.urlopen(r).status)
    
    # Test duplicate
    print('Testing duplicate...')
    r = urllib.request.Request(f'http://localhost:8001/api/workflows/{wid}/steps', method='POST', headers={'Content-Type': 'application/json'}, data=json.dumps({'name': 'Duplicate', 'step_order': 1, 'step_type': 'SIMULATED'}).encode())
    urllib.request.urlopen(r)
except Exception as e:
    print('Error:', e.read().decode() if hasattr(e, 'read') else str(e))
