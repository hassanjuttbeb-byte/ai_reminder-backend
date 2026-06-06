from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.user import User
from app.api.deps import get_current_user
from app.schemas.goal import GoalCreate, GoalResponse
from app.services.goal_service import GoalService

router = APIRouter()

@router.post("/", response_model=GoalResponse, status_code=status.HTTP_201_CREATED, summary="Create a new goal")
def create_goal(goal_in: GoalCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Create a high-level goal or milestone.
    """
    return GoalService.create_goal(db, goal_in, user_id=current_user.id)

@router.get("/", response_model=List[GoalResponse], summary="List all goals")
def read_goals(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retrieve all goals, sorted by target date.
    Supports pagination parameters.
    """
    return GoalService.get_goals(db, user_id=current_user.id, skip=skip, limit=limit)
