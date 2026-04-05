import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.constants import ALL_TASK_TYPES, QUICK_COMMAND_SCOPE_AGENT, QUICK_COMMAND_SCOPES


class QuickCommandCreateRequest(BaseModel):
    name: str
    task_type: str
    params_json: dict[str, Any] = Field(default_factory=dict)
    scope: str
    agent_id: uuid.UUID | None = None

    @field_validator("task_type")
    @classmethod
    def validate_task_type(cls, value: str) -> str:
        if value not in ALL_TASK_TYPES:
            raise ValueError("Unsupported task type")
        return value

    @field_validator("scope")
    @classmethod
    def validate_scope(cls, value: str) -> str:
        if value not in QUICK_COMMAND_SCOPES:
            raise ValueError("Unsupported quick command scope")
        return value

    @model_validator(mode="after")
    def validate_agent_scope(self):
        if self.scope == QUICK_COMMAND_SCOPE_AGENT and self.agent_id is None:
            raise ValueError("agent_id is required for agent scoped quick commands")
        if self.scope != QUICK_COMMAND_SCOPE_AGENT and self.agent_id is not None:
            raise ValueError("agent_id must be null for global quick commands")
        return self


class QuickCommandRead(BaseModel):
    id: uuid.UUID
    name: str
    task_type: str
    params_json: dict[str, Any]
    is_dangerous: bool
    scope: str
    agent_id: uuid.UUID | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuickCommandUpdateRequest(BaseModel):
    name: str | None = None
    params_json: dict[str, Any] | None = None
    scope: str | None = None
    agent_id: uuid.UUID | None = None

    @field_validator("scope")
    @classmethod
    def validate_scope(cls, value: str | None) -> str | None:
        if value is not None and value not in QUICK_COMMAND_SCOPES:
            raise ValueError("Unsupported quick command scope")
        return value

    @model_validator(mode="after")
    def validate_agent_scope(self):
        if self.scope == QUICK_COMMAND_SCOPE_AGENT and self.agent_id is None:
            raise ValueError("agent_id is required when scope is agent")
        if self.scope != QUICK_COMMAND_SCOPE_AGENT and self.scope is not None and self.agent_id is not None:
            raise ValueError("agent_id must be null for global quick commands")
        return self
