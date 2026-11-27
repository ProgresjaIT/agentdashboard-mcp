from typing import Literal, Annotated
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class Model(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Repository(Model):
    id: int = Field(gt=0)
    branch: str
    access: Literal['read','write'] = 'read'


class Goal(Model):
    max_iterations: int = Field(default=3, ge=1, le=100)


class SessionStart(Model):
    request_id: UUID
    agent_profile_id: UUID
    profile_revision: int = Field(ge=0)
    task: str = Field(min_length=1, max_length=50000)
    project_id: int | None = Field(default=None, gt=0)
    workspace: str = ''
    title: str = Field(default='', max_length=200)
    llm_profile_ref: str | None = None
    repository: Repository | None = None
    goal: Goal | None = None


class AutomationConfig(Model):
    request_id: UUID
    name: str = Field(min_length=1, max_length=100)
    prompt: str = Field(min_length=1, max_length=50000)
    profile_id: UUID
    interval_seconds: int = Field(ge=60, le=31622400)
    llm_profile_ref: str | None = None
    project_id: int | None = Field(default=None, gt=0)
    workspace: str = ''
    enabled: bool = False
    memory_enabled: bool = False
    memory: dict = Field(default_factory=dict)
    start_at: datetime | None = None


class AutomationUpdate(AutomationConfig):
    revision: int = Field(ge=1)


def json_value(value):
    if isinstance(value, BaseModel): return value.model_dump(mode='json', exclude_none=False)
    if isinstance(value, UUID): return str(value)
    if isinstance(value, datetime): return value.isoformat()
    if isinstance(value, dict): return {k:json_value(v) for k,v in value.items()}
    if isinstance(value, list): return [json_value(v) for v in value]
    return value
