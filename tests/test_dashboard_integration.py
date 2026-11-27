import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4
import pytest
from mcp import Client
from agentdashboard_mcp.server import create_server
from agentdashboard_mcp.config import Settings


def test_real_http_configuration_start_result_and_replay(tmp_path):
    source = Path(os.environ.get('AD_SOURCE_PATH',Path(__file__).resolve().parents[2]/'AgentDashboard'))
    if not (source/'app.py').exists():
        pytest.skip('Set AD_SOURCE_PATH to an AgentDashboard checkout for cross-repository integration.')
    env = dict(os.environ,AD_DATABASE_PATH=str(tmp_path/'ad.sqlite3'),AD_MCP_API_KEY='integration-test-secret',
               AD_MCP_ROLE='admin',AD_API_KEY='',OPENHANDS_URL='http://unused.test',OPENHANDS_API_KEY='',
               LOADER_URL='',LOADER_DASHBOARD_TOKEN='',PYTHONUNBUFFERED='1')
    process = subprocess.Popen([sys.executable,str(Path(__file__).with_name('dashboard_fixture.py'))],cwd=source,env=env,
                               stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        port_line = process.stdout.readline()
        assert port_line.strip().isdigit(), process.stderr.read() if process.poll() is not None else port_line
        async def run():
            server=create_server(Settings('http://127.0.0.1:'+port_line.strip(),'integration-test-secret','admin'))
            async with Client(server) as client:
                async def call(name,arguments=None):
                    result=await client.call_tool(name,arguments or {})
                    assert not result.is_error, result
                    return json.loads(next(block.text for block in result.content if hasattr(block,'text')))
                capabilities=await call('ad_capabilities')
                assert 'instructions.write.v1' in capabilities['features']
                rid=str(uuid4())
                department=await call('ad_create_department',dict(request_id=rid,name='Integration'))
                assert department['http_status']==201
                again=await call('ad_create_department',dict(request_id=rid,name='Integration'))
                assert again['id']==department['id']
                assert (await call('ad_set_instructions',dict(scope='global',request_id=str(uuid4()),revision=0,text='Test instruction')))['http_status']==200
                profile=await call('ad_create_agent_profile',dict(request_id=str(uuid4()),name='integration',llm_profile_ref='fast',mcp_server_refs=[],common_version=0))
                assert profile['state']=='succeeded'
                start_id=str(uuid4())
                start_config=dict(request_id=start_id,agent_profile_id=profile['id'],profile_revision=1,task='test',project_id=department['id'])
                started=await call('ad_start_session',{'config':start_config})
                assert started.get('id')==start_id, started
                assert (await call('ad_start_session',{'config':start_config}))['id']==start_id
                result=await call('ad_get_result',dict(session_id=start_id))
                assert result['status']=='finished'
                assert result['answer']=='Integration answer'
                message_id=str(uuid4())
                assert (await call('ad_send_message',dict(session_id=start_id,request_id=message_id,text='Continue')))['state']=='saved'
                assert (await call('ad_run_saved_message',dict(session_id=start_id,attempt_id=message_id)))['state']=='done'
                assert (await call('ad_get_result',dict(session_id=start_id,after_message_attempt_id=message_id)))['answer']=='Continued answer'
                automation=await call('ad_create_automation',{'config':dict(request_id=str(uuid4()),name='Test',prompt='Test',profile_id=profile['id'],interval_seconds=60)})
                assert automation['http_status']==201, automation
                integration=await call('ad_create_nextcloud_integration',dict(request_id=str(uuid4()),folder='/Test',session_id=start_id,prompt='Read {path}',enabled=False))
                assert integration['http_status']==201, integration
                updated=await call('ad_update_nextcloud_integration',dict(integration_id=integration['id'],request_id=str(uuid4()),revision=integration['revision'],folder='/Test',session_id=start_id,prompt='Updated {path}',enabled=True))
                assert updated['revision']>integration['revision']
                assert (await call('ad_get_operation',dict(request_id=rid)))['state']=='succeeded'
                audit=await call('ad_list_audit')
                assert any(row['action']=='department.create' for row in audit['items'])
        asyncio.run(run())
    finally:
        process.terminate()
        process.communicate(timeout=15)
