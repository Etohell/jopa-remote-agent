from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InviteCodeCreateRequest(BaseModel):
    expires_in_hours: int = Field(default=24, ge=1, le=720)


class InviteCodeRead(BaseModel):
    id: int
    code: str
    expires_at: datetime
    used_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
