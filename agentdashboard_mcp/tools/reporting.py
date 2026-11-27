"""Typed tools for this domain."""
from uuid import UUID
from typing import Literal
from urllib.parse import quote
from ..models import SessionStart, AutomationConfig, AutomationUpdate


def q(value):
    return quote(str(value), safe='')


def register_tools(register, call):
    @register('read', 'get statistics')
    async def ad_get_statistics() -> dict:
        return await call('GET', '/api/statistics')

    @register('operator', 'sync statistics')
    async def ad_sync_statistics() -> dict:
        return await call('POST', f'/api/statistics/sync', body={})

    @register('read', 'list repositories')
    async def ad_list_repositories() -> dict:
        return await call('GET', f'/api/github/repositories')

    @register('read', 'list branches')
    async def ad_list_branches(repository_id: int) -> dict:
        return await call('GET', f'/api/github/repositories/{repository_id}/branches')

    @register('operator', 'revoke session repository')
    async def ad_revoke_session_repository(session_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/github/revoke', body={})

    @register('read', 'get operation')
    async def ad_get_operation(request_id: UUID) -> dict:
        return await call('GET', f'/api/operations/{request_id}')

    @register('admin', 'list audit')
    async def ad_list_audit(cursor: str | None = None, limit: int = 50) -> dict:
        return await call('GET', f'/api/audit', params=dict(cursor=cursor,limit=limit))
