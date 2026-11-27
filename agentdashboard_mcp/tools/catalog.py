"""Typed tools for this domain."""
from uuid import UUID
from typing import Literal
from urllib.parse import quote
from ..models import SessionStart, AutomationConfig, AutomationUpdate


def q(value):
    return quote(str(value), safe='')


def register_tools(register, call):
    @register('read', 'capabilities')
    async def ad_capabilities() -> dict:
        return await call('GET', f'/api/capabilities')

    @register('read', 'list departments')
    async def ad_list_departments() -> dict:
        return await call('GET', f'/api/projects')

    @register('read', 'list agent profiles')
    async def ad_list_agent_profiles() -> dict:
        return await call('GET', f'/api/agent-profiles')

    @register('read', 'list models')
    async def ad_list_models() -> dict:
        return await call('GET', f'/api/llm-profiles')

    @register('read', 'get profile options')
    async def ad_get_profile_options() -> dict:
        return await call('GET', f'/api/agent-profile-options')

    @register('read', 'diagnostics')
    async def ad_diagnostics() -> dict:
        return await call('GET', f'/api/diagnostics')

    @register('read', 'get agent profile')
    async def ad_get_agent_profile(profile_id: UUID) -> dict:
        return await call('GET', f'/api/agent-profiles/{profile_id}')
