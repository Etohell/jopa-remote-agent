import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.constants import ALL_TASK_TYPES, TASK_STATUSES


class TaskCreateRequest(BaseModel):
    agent_id: uuid.UUID
    task_type: str
    params_json: dict[str, Any] = Field(default_factory=dict)
    admin_password: str | None = None

    @field_validator("task_type")
    @classmethod
    def validate_task_type(cls, value: str) -> str:
        if value not in ALL_TASK_TYPES:
            raise ValueError("Unsupported task type")
        return value


class TaskResultCreateRequest(BaseModel):
    stdout: str = ""
    stderr: str = ""
    exit_code: int
    success: bool

    @model_validator(mode="after")
    def validate_success_matches_exit_code(self):
        if self.success != (self.exit_code == 0):
            raise ValueError("success must match exit_code")
        return self


class TaskRead(BaseModel):
    id: uuid.UUID
    agent_id: uuid.UUID
    task_type: str
    params_json: dict[str, Any]
    status: str
    is_dangerous: bool
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        if value not in TASK_STATUSES:
            raise ValueError("Unsupported task status")
        return value


class TaskDispatchRead(BaseModel):
    id: uuid.UUID
    task_type: str
    params_json: dict[str, Any]
    created_at: datetime


class TaskSubmissionResponse(BaseModel):
    task_id: uuid.UUID
    status: str
    finished_at: datetime
