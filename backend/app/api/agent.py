import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_agent, get_db
from app.models import Agent
from app.schemas.agent import AgentHeartbeatResponse, AgentRegisterRequest, AgentRegisterResponse
from app.schemas.task import TaskDispatchRead, TaskResultCreateRequest, TaskSubmissionResponse
from app.services import agents as agent_service
from app.services import tasks as task_service

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.post("/register", response_model=AgentRegisterResponse, status_code=status.HTTP_201_CREATED)
def register_agent(payload: AgentRegisterRequest, db: Session = Depends(get_db)) -> AgentRegisterResponse:
    token = agent_service.register_agent(db, payload)
    return AgentRegisterResponse(agent_token=token)


@router.post("/heartbeat", response_model=AgentHeartbeatResponse)
def heartbeat(
    agent: Agent = Depends(get_current_agent),
    db: Session = Depends(get_db),
) -> AgentHeartbeatResponse:
    updated_agent = agent_service.heartbeat(db, agent)
    return AgentHeartbeatResponse(status=updated_agent.status, last_seen=updated_agent.last_seen)


@router.get(
    "/tasks/next",
    response_model=TaskDispatchRead,
    responses={204: {"description": "No pending task for this agent"}},
)
def get_next_task(
    agent: Agent = Depends(get_current_agent),
    db: Session = Depends(get_db),
):
    task = task_service.get_next_task_for_agent(db, agent)
    if task is None:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    return task_service.serialize_task_dispatch(task)


@router.post("/tasks/{task_id}/result", response_model=TaskSubmissionResponse)
def submit_task_result(
    task_id: uuid.UUID,
    payload: TaskResultCreateRequest,
    agent: Agent = Depends(get_current_agent),
    db: Session = Depends(get_db),
) -> TaskSubmissionResponse:
    task = task_service.submit_task_result(db, agent, task_id, payload)
    return TaskSubmissionResponse(task_id=task.id, status=task.status, finished_at=task.finished_at)
