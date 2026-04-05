from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.constants import AGENT_STATUS_OFFLINE, AGENT_STATUS_ONLINE
from app.core.security import generate_agent_token, utcnow
from app.models import Agent, InviteCode
from app.schemas.agent import AgentRegisterRequest
from app.services.audit import log_event


def mark_agent_online(db: Session, agent: Agent) -> Agent:
    agent.status = AGENT_STATUS_ONLINE
    agent.last_seen = utcnow()
    db.add(agent)
    db.flush()
    return agent


def register_agent(db: Session, payload: AgentRegisterRequest) -> str:
    invite = db.scalar(
        select(InviteCode).where(InviteCode.code == payload.invite_code).with_for_update()
    )
    if invite is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid invite code")

    now = utcnow()
    if invite.used_at is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invite code already used")
    if invite.expires_at < now:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invite code expired")

    agent = Agent(
        name=payload.name,
        hostname=payload.hostname,
        os_type=payload.os_type,
        ip_address=payload.ip_address,
        status=AGENT_STATUS_ONLINE,
        token=generate_agent_token(),
        last_seen=now,
    )
    db.add(agent)
    db.flush()

    invite.used_at = now
    db.add(invite)

    log_event(
        db,
        event_type="agent_registered",
        actor="agent_register",
        agent_id=agent.id,
        details_json={"hostname": agent.hostname, "invite_code_id": invite.id},
    )

    db.commit()
    return agent.token


def heartbeat(db: Session, agent: Agent) -> Agent:
    mark_agent_online(db, agent)
    db.commit()
    db.refresh(agent)
    return agent


def list_agents(db: Session) -> list[Agent]:
    agents = db.scalars(select(Agent).order_by(Agent.created_at.desc())).all()
    changed = False
    offline_after = timedelta(seconds=settings.agent_offline_after_seconds)
    now = utcnow()

    for agent in agents:
        if agent.last_seen is None or agent.last_seen < now - offline_after:
            if agent.status != AGENT_STATUS_OFFLINE:
                agent.status = AGENT_STATUS_OFFLINE
                db.add(agent)
                changed = True

    if changed:
        db.commit()
        agents = db.scalars(select(Agent).order_by(Agent.created_at.desc())).all()

    return agents
