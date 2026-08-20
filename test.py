import urllib.request, json
try:
    req = urllib.request.Request('http://127.0.0.1:8000/api/workflows', method='POST', headers={'Content-Type': 'application/json'}, data=b'{"name":"test"}')
    res = urllib.request.urlopen(req)
    w = json.loads(res.read())
    print('Created', w)
    wid = w['id']
    for method, path in [('GET', f'/api/workflows/{wid}/steps'), ('POST', f'/api/workflows/{wid}/steps')]:
        r = urllib.request.Request('http://127.0.0.1:8000'+path, method=method, headers={'Content-Type': 'application/json'})
        if method == 'POST': r.data = b'{"name":"teststep","step_order":1,"step_type":"SIMULATED"}'
        print(method, path, urllib.request.urlopen(r).status)
except Exception as e:
    print('Error:', e.read().decode() if hasattr(e, 'read') else str(e))
