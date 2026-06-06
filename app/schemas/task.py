from pydantic import BaseModel, Field, ConfigDict
from datetime import date, time, datetime
from typing import Optional, List

class ReminderBase(BaseModel):
    reminder_datetime: datetime

class ReminderCreate(ReminderBase):
    pass

class ReminderResponse(ReminderBase):
    id: int
    task_id: int
    job_id: Optional[str] = None
    is_sent: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Title of the task")
    description: Optional[str] = Field(None, description="Optional description of the task")
    due_date: Optional[date] = Field(None, description="Optional date when the task is due (YYYY-MM-DD)")
    due_time: Optional[time] = Field(None, description="Optional time when the task is due (HH:MM:SS)")
    email: Optional[str] = Field(None, description="Optional email address to send task reminders to")

class TaskCreate(TaskBase):
    reminder_minutes_before: Optional[int] = Field(None, description="Optional number of minutes before due date/time to send email reminder")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Title of the task")
    description: Optional[str] = Field(None, description="Optional description of the task")
    due_date: Optional[date] = Field(None, description="Optional date when the task is due (YYYY-MM-DD)")
    due_time: Optional[time] = Field(None, description="Optional time when the task is due (HH:MM:SS)")
    email: Optional[str] = Field(None, description="Optional email address to send task reminders to")
    is_completed: Optional[bool] = Field(None, description="True to mark task as completed")
    reminder_minutes_before: Optional[int] = Field(None, description="Optional number of minutes before due date/time to send email reminder")

class TaskResponse(TaskBase):
    id: int
    is_completed: bool
    created_at: datetime
    updated_at: datetime
    reminders: List[ReminderResponse] = []

    model_config = ConfigDict(from_attributes=True)
