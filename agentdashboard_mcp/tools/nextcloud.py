"""Typed tools for this domain."""
from uuid import UUID
from typing import Literal
from urllib.parse import quote
from ..models import SessionStart, AutomationConfig, AutomationUpdate


def q(value):
    return quote(str(value), safe='')


def register_tools(register, call):
    @register('read', 'list nextcloud integrations')
    async def ad_list_nextcloud_integrations() -> dict:
        return await call('GET', f'/api/nextcloud/integrations')

    @register('read', 'get nextcloud integration')
    async def ad_get_nextcloud_integration(integration_id: int) -> dict:
        return await call('GET', f'/api/nextcloud/integrations/{integration_id}')

    @register('admin', 'create nextcloud integration')
    async def ad_create_nextcloud_integration(request_id: UUID, folder: str, session_id: UUID, prompt: str, enabled: bool) -> dict:
        return await call('POST', f'/api/nextcloud/integrations', body=dict(request_id=request_id,folder=folder,session_id=session_id,prompt=prompt,enabled=enabled))

    @register('admin', 'update nextcloud integration')
    async def ad_update_nextcloud_integration(integration_id: int, revision: int, request_id: UUID, folder: str, session_id: UUID, prompt: str, enabled: bool) -> dict:
        return await call('PUT', f'/api/nextcloud/integrations/{integration_id}', body=dict(request_id=request_id,folder=folder,session_id=session_id,prompt=prompt,enabled=enabled,revision=revision))

    @register('admin', 'Usuwa konfigurację przyszłych zdarzeń. Już zakolejkowane dostarczenia pozostają.')
    async def ad_delete_nextcloud_integration(integration_id: int, request_id: UUID, revision: int) -> dict:
        return await call('POST', f'/api/nextcloud/integrations/{integration_id}/delete', body=dict(request_id=request_id,revision=revision))

    @register('read', 'list nextcloud deliveries')
    async def ad_list_nextcloud_deliveries(cursor: str | None = None, limit: int = 50, integration_id: int | None = None) -> dict:
        return await call('GET', f'/api/nextcloud/deliveries', params=dict(cursor=cursor,limit=limit,integration_id=integration_id))

    @register('read', 'get nextcloud setup')
    async def ad_get_nextcloud_setup() -> dict:
        return await call('GET', f'/api/nextcloud/setup')
