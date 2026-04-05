from fastapi import APIRouter

from app.api.agent import router as agent_router
from app.api.host import router as host_router
from app.api.quick_commands import router as quick_commands_router

api_router = APIRouter()
api_router.include_router(agent_router)
api_router.include_router(host_router)
api_router.include_router(quick_commands_router)
