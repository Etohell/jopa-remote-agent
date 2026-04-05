import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, require_host_auth
from app.schemas.agent import AgentRead
from app.schemas.audit_log import AuditLogRead
from app.schemas.invite_code import InviteCodeCreateRequest, InviteCodeRead
from app.schemas.task import TaskCreateRequest, TaskRead
from app.schemas.task_result import TaskResultRead
from app.services import audit as audit_service
from app.services import agents as agent_service
from app.services import invites as invite_service
from app.services import tasks as task_service

router = APIRouter(tags=["host"], dependencies=[Depends(require_host_auth)])


@router.post("/api/invites", response_model=InviteCodeRead, status_code=status.HTTP_201_CREATED)
def create_invite(payload: InviteCodeCreateRequest, db: Session = Depends(get_db)) -> InviteCodeRead:
    invite = invite_service.create_invite(db, payload.expires_in_hours)
    return InviteCodeRead.model_validate(invite, from_attributes=True)


@router.get("/api/invites", response_model=list[InviteCodeRead])
def list_invites(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[InviteCodeRead]:
    invites = invite_service.list_invites(db, limit=limit)
    return [InviteCodeRead.model_validate(invite, from_attributes=True) for invite in invites]


@router.get("/api/agents", response_model=list[AgentRead])
def list_agents(db: Session = Depends(get_db)) -> list[AgentRead]:
    agents = agent_service.list_agents(db)
    return [AgentRead.model_validate(agent, from_attributes=True) for agent in agents]


@router.post("/api/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateRequest, db: Session = Depends(get_db)) -> TaskRead:
    task = task_service.create_task(db, payload)
    return TaskRead(**task_service.serialize_task_for_host(task))


@router.get("/api/tasks", response_model=list[TaskRead])
def list_tasks(db: Session = Depends(get_db)) -> list[TaskRead]:
    tasks = task_service.list_tasks(db)
    return [TaskRead(**task_service.serialize_task_for_host(task)) for task in tasks]


@router.get("/api/tasks/{task_id}", response_model=TaskRead)
def get_task(task_id: uuid.UUID, db: Session = Depends(get_db)) -> TaskRead:
    task = task_service.get_task_for_host(db, task_id)
    return TaskRead(**task_service.serialize_task_for_host(task))


@router.get("/api/tasks/{task_id}/result", response_model=TaskResultRead)
def get_task_result(task_id: uuid.UUID, db: Session = Depends(get_db)) -> TaskResultRead:
    task_result = task_service.get_task_result_for_host(db, task_id)
    return TaskResultRead.model_validate(task_result, from_attributes=True)


@router.get("/api/audit", response_model=list[AuditLogRead])
def list_audit_logs(
    limit: int = Query(default=50, ge=1, le=500),
    event_type: str | None = Query(default=None),
    agent_id: uuid.UUID | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[AuditLogRead]:
    audit_logs = audit_service.list_audit_logs(db, limit=limit, event_type=event_type, agent_id=agent_id)
    return [AuditLogRead.model_validate(audit_log, from_attributes=True) for audit_log in audit_logs]
