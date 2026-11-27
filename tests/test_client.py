import httpx
import pytest
from agentdashboard_mcp.client import DashboardClient


def test_redirect_never_forwards_key():
    calls = []
    def respond(req):
        calls.append(str(req.url))
        return httpx.Response(302, headers={'location':'https://attacker.test/'})
    client = DashboardClient('https://ad.test', 'private-key', transport=httpx.MockTransport(respond))
    result = client.request('GET', '/api/projects')
    assert result['error']['code'] == 'unexpected_redirect'
    assert calls == ['https://ad.test/api/projects']


def test_timeout_does_not_retry_mutation():
    calls = []
    def respond(req):
        calls.append(req)
        raise httpx.ReadTimeout('private-key')
    client = DashboardClient('https://ad.test', 'private-key', transport=httpx.MockTransport(respond))
    result = client.request('POST','/api/sessions',body={'request_id':'stable'})
    assert result['state'] == 'unknown'
    assert result['request_id'] == 'stable'
    assert len(calls) == 1
    assert 'private-key' not in str(result)


def test_pending_is_not_completed_and_no_truncation():
    client = DashboardClient('https://ad.test','key',transport=httpx.MockTransport(lambda r: httpx.Response(202,json={'state':'unknown','answer':'x'*50000})))
    result = client.request('GET','/api/sessions/id/result')
    assert result['http_status'] == 202
    assert result['state'] == 'unknown'
    assert len(result['answer']) == 50000


def test_url_is_fixed_and_invalid_paths_rejected():
    client = DashboardClient('https://ad.test','key')
    for path in ('https://evil.test','//evil.test','/api/../logout','/api/a?token=x'):
        with pytest.raises(ValueError):
            client.request('GET',path)


@pytest.mark.parametrize('response',[
    httpx.Response(302,headers={'location':'/login'}),
    httpx.Response(200,json=['unexpected']),
    httpx.Response(503,json={'error':'temporarily unavailable'}),
])
def test_uncertain_mutation_errors_keep_identity_and_state(response):
    with_client=DashboardClient('https://ad.test','private-key',transport=httpx.MockTransport(lambda r:response))
    try:
        result=with_client.request('POST','/api/agent-profiles',body={'request_id':'original-id'})
        assert result['request_id']=='original-id'
        assert result['state']=='unknown'
    finally:
        with_client.close()


def test_credential_echo_is_masked_in_json_keys_too():
    client=DashboardClient('https://ad.test','private-key',transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'private-key':{'echo':'private-key'}})))
    try:
        assert 'private-key' not in str(client.request('GET','/api/diagnostics'))
    finally:
        client.close()
