"""Typed tools for this domain."""
from uuid import UUID
from typing import Literal
from urllib.parse import quote
from ..models import SessionStart, AutomationConfig, AutomationUpdate


def q(value):
    return quote(str(value), safe='')


def register_tools(register, call):
    @register('read', 'list automations')
    async def ad_list_automations() -> dict:
        return await call('GET', f'/api/automations')

    @register('read', 'get automation')
    async def ad_get_automation(automation_id: int, before: int | None = None) -> dict:
        return await call('GET', f'/api/automations/{automation_id}', params=dict(before=before))

    @register('admin', 'create automation')
    async def ad_create_automation(config: AutomationConfig) -> dict:
        return await call('POST', f'/api/automations', body=config)

    @register('admin', 'update automation')
    async def ad_update_automation(automation_id: int, config: AutomationUpdate) -> dict:
        return await call('PUT', f'/api/automations/{automation_id}', body=config)

    @register('admin', 'set automation enabled')
    async def ad_set_automation_enabled(automation_id: int, request_id: UUID, revision: int, enabled: bool) -> dict:
        return await call('POST', f'/api/automations/{automation_id}/enabled', body=dict(request_id=request_id,revision=revision,enabled=enabled))

    @register('admin', 'Kolejkuje jedno wykonanie. Ten sam request_id zwraca ten sam run, także po zakończeniu.')
    async def ad_run_automation(automation_id: int, request_id: UUID) -> dict:
        return await call('POST', f'/api/automations/{automation_id}/run', body=dict(request_id=request_id))

    @register('admin', 'delete automation')
    async def ad_delete_automation(automation_id: int, request_id: UUID, revision: int) -> dict:
        return await call('DELETE', f'/api/automations/{automation_id}', body=dict(request_id=request_id,revision=revision))

    @register('admin', 'Obsługuje niepotwierdzone wykonanie; zamknięcie rekordu nie zatrzymuje sesji OpenHands.')
    async def ad_retry_automation_run(run_id: UUID, request_id: UUID) -> dict:
        return await call('POST', f'/api/automation-runs/{run_id}/retry', body=dict(request_id=request_id))

    @register('admin', 'Obsługuje niepotwierdzone wykonanie; zamknięcie rekordu nie zatrzymuje sesji OpenHands.')
    async def ad_close_automation_run(run_id: UUID, request_id: UUID) -> dict:
        return await call('POST', f'/api/automation-runs/{run_id}/close', body=dict(request_id=request_id))
