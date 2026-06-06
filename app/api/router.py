from fastapi import APIRouter
from app.api.endpoints import tasks, goals, agent, auth

api_router = APIRouter()

# Register core endpoint groups with appropriate prefixes and tags
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(goals.router, prefix="/goals", tags=["Goals"])
api_router.include_router(agent.router, prefix="/agent", tags=["AI Agent"])
