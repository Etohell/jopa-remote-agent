import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.constants import (
    TASK_STATUS_FAILED,
    TASK_STATUS_PENDING,
    TASK_STATUS_RUNNING,
    TASK_STATUS_SUCCESS,
)
from app.core.security import (
    is_dangerous_task_type,
    prepare_params_for_storage,
    redact_sensitive_params,
    restore_params_for_delivery,
    utcnow,
    verify_password,
)
from app.models import Agent, Task, TaskResult
from app.schemas.task import TaskCreateRequest, TaskResultCreateRequest
from app.services.agents import mark_agent_online
from app.services.audit import log_event


def create_task(db: Session, payload: TaskCreateRequest) -> Task:
    agent = db.get(Agent, payload.agent_id)
    if agent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    is_dangerous = is_dangerous_task_type(payload.task_type)
    actor = "host"

    if is_dangerous:
        if not payload.admin_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="admin_password is required for dangerous tasks",
            )

        if not verify_password(payload.admin_password, settings.admin_password_hash):
            log_event(
                db,
                event_type="dangerous_task_failed_invalid_password",
                actor=actor,
                agent_id=payload.agent_id,
                details_json={"task_type": payload.task_type},
            )
            db.commit()
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid admin password")

    task = Task(
        agent_id=payload.agent_id,
        task_type=payload.task_type,
        params_json={},
        status=TASK_STATUS_PENDING,
        is_dangerous=is_dangerous,
    )
    try:
        task.params_json = prepare_params_for_storage(payload.task_type, payload.params_json)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    db.add(task)
    db.flush()

    log_event(
        db,
        event_type="task_created",
        actor=actor,
        agent_id=payload.agent_id,
        details_json={"task_id": str(task.id), "task_type": task.task_type},
    )

    if is_dangerous:
        log_event(
            db,
            event_type="dangerous_task_created",
            actor=actor,
            agent_id=payload.agent_id,
            details_json={"task_id": str(task.id), "task_type": task.task_type},
        )

    db.commit()
    db.refresh(task)
    return task


def list_tasks(db: Session) -> list[Task]:
    return db.scalars(select(Task).order_by(Task.created_at.desc())).all()


def get_task_for_host(db: Session, task_id: uuid.UUID) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


def get_task_result_for_host(db: Session, task_id: uuid.UUID) -> TaskResult:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task.result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task result not found")
    return task.result


def get_next_task_for_agent(db: Session, agent: Agent) -> Task | None:
    mark_agent_online(db, agent)

    task = db.scalar(
        select(Task)
        .where(Task.agent_id == agent.id, Task.status == TASK_STATUS_PENDING)
        .order_by(Task.created_at.asc())
        .with_for_update(skip_locked=True)
        .limit(1)
    )

    if task is None:
        db.commit()
        return None

    task.status = TASK_STATUS_RUNNING
    task.started_at = utcnow()
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def submit_task_result(
    db: Session,
    agent: Agent,
    task_id: uuid.UUID,
    payload: TaskResultCreateRequest,
) -> Task:
    task = db.scalar(select(Task).where(Task.id == task_id).with_for_update())
    if task is None or task.agent_id != agent.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if task.result is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Task result already submitted")

    if task.status != TASK_STATUS_RUNNING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Task is not in running state",
        )

    expected_success = payload.exit_code == 0
    if payload.success != expected_success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="success must match exit_code",
        )

    mark_agent_online(db, agent)

    task_result = TaskResult(
        task_id=task.id,
        stdout=payload.stdout,
        stderr=payload.stderr,
        exit_code=payload.exit_code,
        success=expected_success,
    )
    db.add(task_result)

    task.status = TASK_STATUS_SUCCESS if expected_success else TASK_STATUS_FAILED
    if task.started_at is None:
        task.started_at = utcnow()
    task.finished_at = utcnow()
    db.add(task)

    db.commit()
    db.refresh(task)
    return task


def serialize_task(task: Task) -> dict:
    return {
        "id": task.id,
        "agent_id": task.agent_id,
        "task_type": task.task_type,
        "params_json": restore_params_for_delivery(task.task_type, task.params_json),
        "status": task.status,
        "is_dangerous": task.is_dangerous,
        "created_at": task.created_at,
        "started_at": task.started_at,
        "finished_at": task.finished_at,
    }


def serialize_task_for_host(task: Task) -> dict:
    return {
        "id": task.id,
        "agent_id": task.agent_id,
        "task_type": task.task_type,
        "params_json": redact_sensitive_params(task.task_type, task.params_json),
        "status": task.status,
        "is_dangerous": task.is_dangerous,
        "created_at": task.created_at,
        "started_at": task.started_at,
        "finished_at": task.finished_at,
    }


def serialize_task_dispatch(task: Task) -> dict:
    return {
        "id": task.id,
        "task_type": task.task_type,
        "params_json": restore_params_for_delivery(task.task_type, task.params_json),
        "created_at": task.created_at,
    }
