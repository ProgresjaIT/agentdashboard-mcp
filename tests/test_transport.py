import asyncio
import socket
import threading
import time
import uvicorn
from mcp import Client
from mcp.server.transport_security import TransportSecuritySettings
from agentdashboard_mcp.config import Settings
from agentdashboard_mcp.server import create_server


def test_native_http_initialize_and_tools_without_dashboard():
    server=create_server(Settings('http://127.0.0.1:1','test-key','read'))
    app=server.streamable_http_app(stateless_http=True,host='127.0.0.1',transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,allowed_hosts=['127.0.0.1:*'],allowed_origins=[]))
    sock=socket.socket()
    sock.bind(('127.0.0.1',0))
    port=sock.getsockname()[1]
    worker=uvicorn.Server(uvicorn.Config(app,log_level='error'))
    thread=threading.Thread(target=lambda:worker.run(sockets=[sock]),daemon=True)
    thread.start()
    try:
        deadline=time.monotonic()+10
        while not worker.started and time.monotonic()<deadline:
            time.sleep(.02)
        assert worker.started
        async def run():
            async with Client(f'http://127.0.0.1:{port}/mcp') as client:
                assert 'ad_capabilities' in {t.name for t in (await client.list_tools()).tools}
        asyncio.run(run())
    finally:
        worker.should_exit=True
        thread.join(10)
        sock.close()
        assert not thread.is_alive()
