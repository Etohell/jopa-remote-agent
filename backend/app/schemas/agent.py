import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AgentRegisterRequest(BaseModel):
    invite_code: str
    name: str
    hostname: str
    os_type: str
    ip_address: str


class AgentRegisterResponse(BaseModel):
    agent_token: str


class AgentHeartbeatResponse(BaseModel):
    status: str
    last_seen: datetime


class AgentRead(BaseModel):
    id: uuid.UUID
    name: str
    hostname: str
    os_type: str
    ip_address: str
    status: str
    last_seen: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
