import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TaskResultRead(BaseModel):
    id: uuid.UUID
    task_id: uuid.UUID
    stdout: str
    stderr: str
    exit_code: int
    success: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
