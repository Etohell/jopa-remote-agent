from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLog


def log_event(
    db: Session,
    event_type: str,
    actor: str,
    agent_id=None,
    details_json: dict[str, Any] | None = None,
) -> AuditLog:
    audit_log = AuditLog(
        event_type=event_type,
        actor=actor,
        agent_id=agent_id,
        details_json=details_json or {},
    )
    db.add(audit_log)
    db.flush()
    return audit_log


def list_audit_logs(
    db: Session,
    *,
    limit: int = 50,
    event_type: str | None = None,
    agent_id=None,
) -> list[AuditLog]:
    query = select(AuditLog)
    if event_type:
        query = query.where(AuditLog.event_type == event_type)
    if agent_id is not None:
        query = query.where(AuditLog.agent_id == agent_id)

    return db.scalars(query.order_by(AuditLog.created_at.desc()).limit(limit)).all()
