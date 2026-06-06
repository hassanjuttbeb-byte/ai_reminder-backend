from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
from typing import Optional

class GoalBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Title of the goal")
    description: Optional[str] = Field(None, description="Optional description of the goal")
    target_date: Optional[date] = Field(None, description="Optional target date to achieve the goal (YYYY-MM-DD)")

class GoalCreate(GoalBase):
    pass

class GoalUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    target_date: Optional[date] = None
    is_completed: Optional[bool] = None

class GoalResponse(GoalBase):
    id: int
    is_completed: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
