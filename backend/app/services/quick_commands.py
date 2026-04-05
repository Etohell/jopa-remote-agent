import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import QUICK_COMMAND_SCOPE_AGENT, QUICK_COMMAND_SCOPE_GLOBAL
from app.core.security import (
    is_dangerous_task_type,
    prepare_params_for_storage,
    redact_sensitive_params,
    restore_params_for_delivery,
)
from app.models import Agent, QuickCommand
from app.schemas.quick_command import QuickCommandCreateRequest, QuickCommandUpdateRequest
from app.services.audit import log_event


def create_quick_command(db: Session, payload: QuickCommandCreateRequest) -> QuickCommand:
    if payload.scope == QUICK_COMMAND_SCOPE_GLOBAL:
        payload_agent_id = None
    else:
        payload_agent_id = payload.agent_id

    if payload.scope == QUICK_COMMAND_SCOPE_AGENT:
        agent = db.get(Agent, payload_agent_id)
        if agent is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    try:
        prepared_params = prepare_params_for_storage(payload.task_type, payload.params_json)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    quick_command = QuickCommand(
        name=payload.name,
        task_type=payload.task_type,
        params_json=prepared_params,
        is_dangerous=is_dangerous_task_type(payload.task_type),
        scope=payload.scope,
        agent_id=payload_agent_id,
    )
    db.add(quick_command)
    db.flush()

    log_event(
        db,
        event_type="quick_command_created",
        actor="host",
        agent_id=quick_command.agent_id,
        details_json={
            "quick_command_id": str(quick_command.id),
            "task_type": quick_command.task_type,
            "scope": quick_command.scope,
        },
    )

    db.commit()
    db.refresh(quick_command)
    return quick_command


def list_quick_commands(db: Session) -> list[QuickCommand]:
    return db.scalars(select(QuickCommand).order_by(QuickCommand.created_at.desc())).all()


def delete_quick_command(db: Session, quick_command_id: uuid.UUID) -> None:
    quick_command = db.get(QuickCommand, quick_command_id)
    if quick_command is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quick command not found")

    log_event(
        db,
        event_type="quick_command_deleted",
        actor="host",
        agent_id=quick_command.agent_id,
        details_json={
            "quick_command_id": str(quick_command.id),
            "task_type": quick_command.task_type,
            "scope": quick_command.scope,
        },
    )
    db.delete(quick_command)
    db.commit()


def update_quick_command(
    db: Session,
    quick_command_id: uuid.UUID,
    payload: QuickCommandUpdateRequest,
) -> QuickCommand:
    quick_command = db.get(QuickCommand, quick_command_id)
    if quick_command is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quick command not found")

    effective_scope = payload.scope if payload.scope is not None else quick_command.scope
    effective_agent_id = quick_command.agent_id

    if payload.scope == QUICK_COMMAND_SCOPE_GLOBAL:
        effective_agent_id = None
    elif payload.scope == QUICK_COMMAND_SCOPE_AGENT:
        effective_agent_id = payload.agent_id
    elif payload.agent_id is not None:
        effective_agent_id = payload.agent_id

    if effective_scope == QUICK_COMMAND_SCOPE_GLOBAL:
        if payload.scope is None and payload.agent_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="agent_id cannot be updated while quick command scope is global",
            )
        effective_agent_id = None

    if effective_scope == QUICK_COMMAND_SCOPE_AGENT:
        if effective_agent_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="agent_id is required for agent scoped quick commands",
            )
        agent = db.get(Agent, effective_agent_id)
        if agent is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    if payload.params_json is not None:
        try:
            quick_command.params_json = prepare_params_for_storage(quick_command.task_type, payload.params_json)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    if payload.name is not None:
        quick_command.name = payload.name

    quick_command.scope = effective_scope
    quick_command.agent_id = effective_agent_id
    quick_command.is_dangerous = is_dangerous_task_type(quick_command.task_type)

    db.add(quick_command)
    log_event(
        db,
        event_type="quick_command_updated",
        actor="host",
        agent_id=quick_command.agent_id,
        details_json={
            "quick_command_id": str(quick_command.id),
            "task_type": quick_command.task_type,
            "scope": quick_command.scope,
        },
    )
    db.commit()
    db.refresh(quick_command)
    return quick_command


def serialize_quick_command(quick_command: QuickCommand) -> dict:
    return {
        "id": quick_command.id,
        "name": quick_command.name,
        "task_type": quick_command.task_type,
        "params_json": restore_params_for_delivery(quick_command.task_type, quick_command.params_json),
        "is_dangerous": quick_command.is_dangerous,
        "scope": quick_command.scope,
        "agent_id": quick_command.agent_id,
        "created_at": quick_command.created_at,
    }


def serialize_quick_command_for_host(quick_command: QuickCommand) -> dict:
    return {
        "id": quick_command.id,
        "name": quick_command.name,
        "task_type": quick_command.task_type,
        "params_json": redact_sensitive_params(quick_command.task_type, quick_command.params_json),
        "is_dangerous": quick_command.is_dangerous,
        "scope": quick_command.scope,
        "agent_id": quick_command.agent_id,
        "created_at": quick_command.created_at,
    }
