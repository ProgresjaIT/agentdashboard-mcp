"""Check adapter-emitted methods/paths against the real Dashboard and its roles."""
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
import pytest
from mcp import Client
from agentdashboard_mcp.config import Settings
from agentdashboard_mcp.server import create_server


def example(schema, root):
    if '$ref' in schema:
        return example(root['$defs'][schema['$ref'].rsplit('/',1)[-1]],root)
    if 'anyOf' in schema:
        return example(next(s for s in schema['anyOf'] if s.get('type')!='null'),root)
    if 'enum' in schema: return schema['enum'][0]
    if schema.get('type')=='object':
        return {key:example(schema['properties'][key],root) for key in schema.get('required',[])}
    if schema.get('type')=='array': return []
    if schema.get('type')=='boolean': return False
    if schema.get('type')=='integer': return max(1,schema.get('minimum',1))
    if schema.get('format')=='uuid': return '10000000-0000-0000-0000-000000000001'
    return 'example'


def test_every_tool_emits_existing_endpoint_accessible_to_its_role(tmp_path):
    source=Path(os.environ.get('AD_SOURCE_PATH',Path(__file__).resolve().parents[2]/'AgentDashboard'))
    if not (source/'app.py').exists(): pytest.skip('Requires AgentDashboard checkout or AD_SOURCE_PATH')
    class Backend:
        def __init__(self): self.calls=[]
        def request(self,method,path,**kwargs):
            self.calls.append((method,path))
            return {'http_status':200,'features':['profiles.write.v1','common_mcp.write.v1','instructions.write.v1',
                'departments.write.v1','nextcloud.write.v1','loader.admin.v1','automation.run_idempotency.v1']}
    records=[]
    async def run():
        backend=Backend()
        minimum_role={}
        for role in ('read','operator','admin'):
            async with Client(create_server(Settings('http://unused.test','key',role),backend)) as client:
                for tool in (await client.list_tools()).tools:
                    if tool.name in minimum_role: continue
                    minimum_role[tool.name]=role
                    args=example(tool.input_schema,tool.input_schema)
                    if 'finding_id' in args: args['finding_id']='a'*64
                    backend.calls.clear()
                    result=await client.call_tool(tool.name,args)
                    assert not result.is_error,(tool.name,result)
                    records.extend({'tool':tool.name,'role':role,'method':m,'path':p} for m,p in backend.calls)
    asyncio.run(run())
    script='''
import json,sys
from app import app
from api_access import authenticate_api
errors=[]
for item in json.load(sys.stdin):
    app.config['AD_MCP_ROLE']=item['role']
    with app.test_request_context(item['path'],method=item['method'],headers={'Authorization':'Bearer test-key'}):
        try:
            app.url_map.bind('localhost').match(item['path'],method=item['method'])
            if authenticate_api() is not None: errors.append(dict(item,error='forbidden'))
        except Exception as error: errors.append(dict(item,error=type(error).__name__))
print(json.dumps(errors))
'''
    env=dict(os.environ,AD_DATABASE_PATH=str(tmp_path/'contract.sqlite3'),AD_MCP_API_KEY='test-key',AD_API_KEY='',
             OPENHANDS_URL='',LOADER_URL='')
    checked=subprocess.run([sys.executable,'-c',script],cwd=source,env=env,input=json.dumps(records),
                           capture_output=True,text=True,timeout=30)
    assert checked.returncode==0,checked.stderr
    assert json.loads(checked.stdout)==[],checked.stdout
