"""Typed tools for this domain."""
from uuid import UUID
from typing import Literal
from urllib.parse import quote
from ..models import SessionStart, AutomationConfig, AutomationUpdate


def q(value):
    return quote(str(value), safe='')


def register_tools(register, call):
    @register('read', 'mcp health')
    async def ad_mcp_health() -> dict:
        return await call('GET', f'/api/mcp/health')

    @register('read', 'list mcp jobs')
    async def ad_list_mcp_jobs(status: str | None = None, limit: int = 50) -> dict:
        return await call('GET', f'/api/mcp/jobs', params=dict(status=status,limit=limit))

    @register('read', 'get mcp job')
    async def ad_get_mcp_job(job_id: UUID) -> dict:
        return await call('GET', f'/api/mcp/jobs/{job_id}')

    @register('read', 'list mcp servers')
    async def ad_list_mcp_servers() -> dict:
        return await call('GET', f'/api/mcp/servers')

    @register('read', 'get mcp server')
    async def ad_get_mcp_server(name: str) -> dict:
        return await call('GET', f'/api/mcp/servers/{q(name)}')

    @register('read', 'get mcp logs')
    async def ad_get_mcp_logs(name: str, lines: int = 100) -> dict:
        return await call('GET', f'/api/mcp/servers/{q(name)}/logs', params=dict(lines=lines))

    @register('admin', 'Zatwierdza instalację na polecenie administratora. Sekrety muszą być wcześniej ustawione w panelu. Czerwony wynik blokuje instalację.')
    async def ad_approve_mcp_job(job_id: UUID, request_id: UUID, profile_name: str, accept_risk: bool = False) -> dict:
        return await call('POST', f'/api/mcp/jobs/{job_id}/approve', body=dict(request_id=request_id,profile_name=profile_name,accept_risk=accept_risk))

    @register('admin', 'Jawna ocena sygnału skanera z uzasadnieniem. Zmienia ocenę ryzyka, nie uruchamia instalacji.')
    async def ad_review_mcp_finding(job_id: UUID, finding_id: str, request_id: UUID, dismissed: bool, reason: str) -> dict:
        return await call('POST', f'/api/mcp/jobs/{job_id}/findings/{q(finding_id)}/review', body=dict(request_id=request_id,dismissed=dismissed,reason=reason))

    @register('admin', 'delete mcp job')
    async def ad_delete_mcp_job(job_id: UUID, request_id: UUID) -> dict:
        return await call('POST', f'/api/mcp/jobs/{job_id}/delete', body=dict(request_id=request_id))

    @register('admin', 'Zmienia stan serwera MCP. Stop/restart przerywają dostęp; delete usuwa rejestrację i archiwizuje katalog.')
    async def ad_start_mcp_server(name: str, request_id: UUID) -> dict:
        return await call('POST', f'/api/mcp/servers/{q(name)}/start', body=dict(request_id=request_id))

    @register('admin', 'Zmienia stan serwera MCP. Stop/restart przerywają dostęp; delete usuwa rejestrację i archiwizuje katalog.')
    async def ad_stop_mcp_server(name: str, request_id: UUID) -> dict:
        return await call('POST', f'/api/mcp/servers/{q(name)}/stop', body=dict(request_id=request_id))

    @register('admin', 'Zmienia stan serwera MCP. Stop/restart przerywają dostęp; delete usuwa rejestrację i archiwizuje katalog.')
    async def ad_restart_mcp_server(name: str, request_id: UUID) -> dict:
        return await call('POST', f'/api/mcp/servers/{q(name)}/restart', body=dict(request_id=request_id))

    @register('admin', 'Zmienia stan serwera MCP. Stop/restart przerywają dostęp; delete usuwa rejestrację i archiwizuje katalog.')
    async def ad_delete_mcp_server(name: str, request_id: UUID, confirm_name: str) -> dict:
        return await call('POST', f'/api/mcp/servers/{q(name)}/delete', body=dict(request_id=request_id,confirm_name=confirm_name))

    @register('read', 'Link do formularza sekretów serwera. Nie odczytuje wartości sekretów.')
    async def ad_get_mcp_setup(name: str) -> dict:
        result = await call('GET', f'/api/mcp/servers/{q(name)}')
        if result.get('http_status') == 200:
            return dict(dashboard_path=f'/mcp/servers/{q(name)}', secrets=result.get('secrets', []))
        return result
