"""Typed tools for this domain."""
from uuid import UUID
from typing import Literal
from urllib.parse import quote
from ..models import SessionStart, AutomationConfig, AutomationUpdate


def q(value):
    return quote(str(value), safe='')


def register_tools(register, call):
    @register('read', 'list sessions')
    async def ad_list_sessions(status: str = 'all', department: str = 'all', archived: bool = False, page_id: str | None = None) -> dict:
        return await call('GET', f'/api/sessions', params=dict(status=status,department=department,archived=archived,page_id=page_id))

    @register('read', 'get session')
    async def ad_get_session(session_id: UUID) -> dict:
        return await call('GET', f'/api/sessions/{session_id}')

    @register('operator', 'Uruchamia nową sesję. Zachowaj request_id po timeoucie; 202 nie potwierdza startu. Koszt wykonania zależy od agenta.')
    async def ad_start_session(config: SessionStart) -> dict:
        return await call('POST', f'/api/sessions', body=config)

    @register('operator', 'Sprawdza start; może dokończyć zapis tytułu i przypisania działu.')
    async def ad_get_launch(request_id: UUID) -> dict:
        return await call('GET', f'/api/session-launches/{request_id}')

    @register('read', 'Pełna odpowiedź, koszt i status. Dla kontynuacji wskaż próbę wiadomości, aby nie odebrać poprzedniej odpowiedzi.')
    async def ad_get_result(session_id: UUID, after_message_attempt_id: UUID | None = None) -> dict:
        return await call('GET', f'/api/sessions/{session_id}/result', params=dict(after_message_attempt_id=after_message_attempt_id))

    @register('read', 'get events')
    async def ad_get_events(session_id: UUID, page_id: str | None = None) -> dict:
        return await call('GET', f'/api/sessions/{session_id}/events', params=dict(page_id=page_id))

    @register('operator', 'Wysyła wiadomość do istniejącej sesji. Nie ponawiaj wysyłki z nowym UUID po utracie odpowiedzi.')
    async def ad_send_message(session_id: UUID, request_id: UUID, text: str) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/messages', body=dict(request_id=request_id,text=text))

    @register('read', 'get pending message')
    async def ad_get_pending_message(session_id: UUID) -> dict:
        return await call('GET', f'/api/sessions/{session_id}/messages/pending')

    @register('operator', 'check message')
    async def ad_check_message(session_id: UUID, attempt_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/messages/{attempt_id}/check', body={})

    @register('operator', 'run saved message')
    async def ad_run_saved_message(session_id: UUID, attempt_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/messages/{attempt_id}/run', body={})

    @register('operator', 'dismiss message attempt')
    async def ad_dismiss_message_attempt(session_id: UUID, attempt_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/messages/{attempt_id}/dismiss', body={})

    @register('operator', 'pause session')
    async def ad_pause_session(session_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/pause', body={})

    @register('operator', 'resume session')
    async def ad_resume_session(session_id: UUID) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/resume', body={})

    @register('operator', 'set title')
    async def ad_set_title(session_id: UUID, title: str) -> dict:
        return await call('POST', f'/api/sessions/{session_id}/title', body=dict(title=title))

    @register('operator', 'set department')
    async def ad_set_department(session_id: UUID, project_id: int | None) -> dict:
        return await call('PUT', f'/api/sessions/{session_id}/project', body=dict(project_id=project_id))

    @register('operator', 'set archived')
    async def ad_set_archived(session_id: UUID, archived: bool) -> dict:
        return await call('PUT', f'/api/sessions/{session_id}/archive', body=dict(archived=archived))
