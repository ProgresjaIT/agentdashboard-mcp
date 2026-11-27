"""Typed tools for this domain."""
from uuid import UUID
from typing import Literal
from urllib.parse import quote
from ..models import SessionStart, AutomationConfig, AutomationUpdate


def q(value):
    return quote(str(value), safe='')


def register_tools(register, call):
    @register('read', 'get goal')
    async def ad_get_goal(session_id: UUID) -> dict:
        return await call('GET', f'/api/sessions/{session_id}/goal')

    @register('operator', 'start goal')
    async def ad_start_goal(session_id: UUID, request_id: UUID, objective: str, max_iterations: int = 3) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/goal', body=dict(request_id=request_id,objective=objective,max_iterations=max_iterations))

    @register('operator', 'Steruje pętlą celu. Zatrzymanie celu nie gwarantuje pauzy bieżącej pracy.')
    async def ad_stop_goal(session_id: UUID, request_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/goal/stop', body=dict(request_id=request_id))

    @register('operator', 'Steruje pętlą celu. Zatrzymanie celu nie gwarantuje pauzy bieżącej pracy.')
    async def ad_resume_goal(session_id: UUID, request_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/goal/resume', body=dict(request_id=request_id))
