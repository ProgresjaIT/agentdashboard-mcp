import asyncio
import json
from uuid import uuid4
from mcp import Client
from agentdashboard_mcp.server import create_server
from agentdashboard_mcp.config import Settings


class Backend:
    def __init__(self): self.calls = []
    def request(self, method, path, **kwargs):
        self.calls.append((method,path,kwargs))
        return {'id':'result','state':'unknown','http_status':202}


def test_handshake_is_offline_and_tool_preserves_request_id():
    async def run():
        backend = Backend()
        server = create_server(Settings('https://ad.test','secret','admin'), backend)
        async with Client(server) as client:
            listed = await client.list_tools()
            names = {t.name for t in listed.tools}
            assert {'ad_start_session','ad_set_instructions','ad_approve_mcp_job','ad_get_operation'} <= names
            assert not backend.calls
            rid = str(uuid4())
            result = await client.call_tool('ad_pause_session', {'session_id':rid})
            assert not result.is_error
            assert backend.calls[0][1] == '/api/sessions/'+rid+'/pause'
    asyncio.run(run())


def test_read_toolset_excludes_writes():
    async def run():
        async with Client(create_server(Settings('https://ad.test','secret','read'), Backend())) as client:
            names = {t.name for t in (await client.list_tools()).tools}
            assert 'ad_get_result' in names
            assert 'ad_pause_session' not in names
            assert 'ad_approve_mcp_job' not in names
    asyncio.run(run())


def test_old_dashboard_cannot_receive_non_idempotent_run():
    async def run():
        backend=Backend()
        async with Client(create_server(Settings('https://ad.test','secret','admin'),backend)) as client:
            result=await client.call_tool('ad_run_automation',{'automation_id':1,'request_id':str(uuid4())})
            data=json.loads(result.content[0].text)
            assert data['error']['code']=='unsupported_capability'
            assert [(c[0],c[1]) for c in backend.calls]==[('GET','/api/capabilities')]
    asyncio.run(run())


def test_all_tools_have_closed_domain_schemas_and_role_subsets():
    async def run():
        catalogs={}
        for role in ('read','operator','admin'):
            async with Client(create_server(Settings('https://ad.test','secret',role),Backend())) as client:
                items=(await client.list_tools()).tools
                catalogs[role]={t.name for t in items}
                for tool in items:
                    schema=tool.input_schema
                    assert not {'secrets','token','api_key','url','path','body'} & set(schema.get('properties',{}))
        assert catalogs['read'] < catalogs['operator'] < catalogs['admin']
        assert len(catalogs['admin'])==78
    asyncio.run(run())
