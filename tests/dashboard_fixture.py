"""Isolated Flask process for integration tests; never connects to production."""
import os
import sys
sys.path.insert(0, os.getcwd())
from app import app
import app as module
from tests.test_launch import FakeOpenHands
from werkzeug.serving import make_server


fake = FakeOpenHands()
original_post = fake.post
original_get = fake.get
profiles = {'coding':dict(fake.profile,llm_profile_ref='fast')}
events=[]

def get(path, **kwargs):
    if path == '/api/agent-profiles': return {'profiles':list(profiles.values())}
    if path == '/api/settings': return {'agent_settings':{'mcp_config':{'repo':{}}}}
    if path.startswith('/api/agent-profiles/'):
        return {'profile':profiles[path.rsplit('/',1)[-1]]}
    return original_get(path,**kwargs)
fake.get=get
def post(path, body):
    if path.startswith('/api/agent-profiles/') and not path.endswith('/materialize'):
        profiles[body['name']]=dict(body,revision=body.get('revision',0)+1)
        return {'success':True}
    if path.endswith('/events'):
        events.insert(0,{'id':'continuation-user','kind':'MessageEvent','source':'user','llm_message':body})
        return {'success':True}
    if path.endswith('/run'):
        events.insert(0,{'id':'continuation-answer','kind':'MessageEvent','source':'agent','llm_message':{'content':[{'type':'text','text':'Continued answer'}]}})
        return {'success':True}
    result = original_post(path, body)
    if 'conversation_id' in body:
        fake.created[body['conversation_id']]['execution_status'] = 'finished'
        events.insert(0,{'id':'answer','kind':'MessageEvent','source':'agent','llm_message':{'content':[{'type':'text','text':'Integration answer'}]}})
    return result
fake.post = post
fake.page = lambda *a, **k: {'items':events, 'next_page_id':None}
module.client = lambda: fake
server = make_server('127.0.0.1',0,app)
print(server.server_port,flush=True)
server.serve_forever()
