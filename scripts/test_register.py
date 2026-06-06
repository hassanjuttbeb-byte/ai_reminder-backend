import json
import sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

url = 'http://127.0.0.1:8000/auth/register'
payload = {"email": "test+probe@example.com", "password": "Password123!"}

req = Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type':'application/json'})
try:
    with urlopen(req, timeout=10) as resp:
        print('STATUS', resp.status)
        body = resp.read().decode('utf-8')
        try:
            print('BODY', json.dumps(json.loads(body), indent=2))
        except Exception:
            print('BODY', body[:500])
except HTTPError as e:
    print('HTTPERROR', e.code)
    try:
        print(e.read().decode('utf-8'))
    except Exception:
        pass
    sys.exit(1)
except URLError as e:
    print('URLERROR', e.reason)
    sys.exit(1)
except Exception as e:
    print('ERROR', repr(e))
    sys.exit(1)
