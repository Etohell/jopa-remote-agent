import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    id: uuid.UUID
    event_type: str
    actor: str
    agent_id: uuid.UUID | None
    details_json: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
