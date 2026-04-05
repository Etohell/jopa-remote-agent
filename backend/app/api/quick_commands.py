import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, require_host_auth
from app.schemas.quick_command import QuickCommandCreateRequest, QuickCommandRead, QuickCommandUpdateRequest
from app.services import quick_commands as quick_command_service

router = APIRouter(
    prefix="/api/quick-commands",
    tags=["quick-commands"],
    dependencies=[Depends(require_host_auth)],
)


@router.get("", response_model=list[QuickCommandRead])
def list_quick_commands(db: Session = Depends(get_db)) -> list[QuickCommandRead]:
    quick_commands = quick_command_service.list_quick_commands(db)
    return [
        QuickCommandRead(**quick_command_service.serialize_quick_command_for_host(quick_command))
        for quick_command in quick_commands
    ]


@router.post("", response_model=QuickCommandRead, status_code=status.HTTP_201_CREATED)
def create_quick_command(
    payload: QuickCommandCreateRequest,
    db: Session = Depends(get_db),
) -> QuickCommandRead:
    quick_command = quick_command_service.create_quick_command(db, payload)
    return QuickCommandRead(**quick_command_service.serialize_quick_command_for_host(quick_command))


@router.patch("/{quick_command_id}", response_model=QuickCommandRead)
def update_quick_command(
    quick_command_id: uuid.UUID,
    payload: QuickCommandUpdateRequest,
    db: Session = Depends(get_db),
) -> QuickCommandRead:
    quick_command = quick_command_service.update_quick_command(db, quick_command_id, payload)
    return QuickCommandRead(**quick_command_service.serialize_quick_command_for_host(quick_command))


@router.delete("/{quick_command_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quick_command(quick_command_id: uuid.UUID, db: Session = Depends(get_db)) -> Response:
    quick_command_service.delete_quick_command(db, quick_command_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
