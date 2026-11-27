"""Fixed-origin HTTP client. Never retries writes or follows redirects."""
from urllib.parse import urlsplit, unquote
import httpx
from .config import Settings


class DashboardClient:
    def __init__(self, base_url, api_key, *, transport=None):
        Settings(base_url, api_key)
        self._key = api_key
        self._base = base_url.rstrip('/')
        self._http = httpx.Client(transport=transport, follow_redirects=False, trust_env=False,
                                 headers={'Authorization':'Bearer '+api_key,'Accept':'application/json'})

    def close(self):
        self._http.close()

    def _redact(self, value):
        if isinstance(value, str): return value.replace(self._key, '[REDACTED]')
        if isinstance(value, dict): return {self._redact(k):self._redact(v) for k,v in value.items()}
        if isinstance(value, list): return [self._redact(v) for v in value]
        return value

    def request(self, method, path, *, params=None, body=None):
        decoded = unquote(path)
        if (not path.startswith('/api/') or urlsplit(path).query or urlsplit(path).fragment
                or '..' in decoded.split('/') or '\\' in decoded or any(ord(c)<32 for c in decoded)):
            raise ValueError('Only fixed AgentDashboard API paths are allowed.')
        timeout = 180 if path.endswith('/delete') else 30 if method == 'GET' else 60
        try:
            response = self._http.request(method, self._base+path, params=params, json=body,
                                          timeout=httpx.Timeout(timeout, connect=5))
        except httpx.HTTPError:
            return {'state':'unknown' if method != 'GET' else 'unavailable',
                    'request_id':(body or {}).get('request_id'),
                    'error':{'code':'transport_error','message':'Brak potwierdzenia. Sprawdź stan operacji; nie twórz nowego request_id.'}}
        if 300 <= response.status_code < 400:
            return self._redact({'http_status':response.status_code, 'request_id':(body or {}).get('request_id'),
                                'state':'unknown' if method != 'GET' else 'unavailable',
                                'error':{'code':'unexpected_redirect','message':'Dashboard zwrócił przekierowanie; klucz nie został przekazany dalej.'}})
        try:
            data = response.json()
        except ValueError:
            data = {'error':{'code':'unsupported_capability' if response.status_code == 404 else 'invalid_response','message':'Dashboard nie zwrócił JSON.'},
                    'state':'unknown' if method != 'GET' else 'unavailable', 'request_id':(body or {}).get('request_id')}
        if not isinstance(data, dict):
            data = {'error':{'code':'invalid_response','message':'Oczekiwano obiektu JSON.'},
                    'state':'unknown' if method != 'GET' else 'unavailable'}
        if isinstance(data.get('error'), str):
            data['error'] = {'code':data.pop('code', 'http_error'), 'message':data['error']}
        if response.status_code == 404:
            data.setdefault('error', {'code':'unsupported_capability','message':'Zasób lub funkcja API nie istnieje; sprawdź ad_capabilities.'})
        if (body or {}).get('request_id'):
            data.setdefault('request_id',body['request_id'])
        if response.status_code >= 500:
            data.setdefault('state','unknown' if method != 'GET' else 'unavailable')
        elif response.status_code >= 400:
            data.setdefault('state','failed')
        elif response.status_code == 202:
            data.setdefault('state','pending')
        return self._redact(dict(data, http_status=response.status_code))
