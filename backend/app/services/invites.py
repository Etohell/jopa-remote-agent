from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.security import generate_invite_code, utcnow
from app.models import InviteCode
from app.services.audit import log_event


def create_invite(db: Session, expires_in_hours: int | None = None) -> InviteCode:
    ttl_hours = expires_in_hours or settings.invite_code_ttl_hours

    code = generate_invite_code()
    while db.scalar(select(InviteCode).where(InviteCode.code == code)) is not None:
        code = generate_invite_code()

    invite = InviteCode(
        code=code,
        expires_at=utcnow() + timedelta(hours=ttl_hours),
    )
    db.add(invite)
    db.flush()

    log_event(
        db,
        event_type="invite_created",
        actor="host",
        details_json={"invite_code_id": invite.id, "expires_in_hours": ttl_hours},
    )

    db.commit()
    db.refresh(invite)
    return invite


def list_invites(db: Session, *, limit: int = 100) -> list[InviteCode]:
    return db.scalars(select(InviteCode).order_by(InviteCode.created_at.desc()).limit(limit)).all()
