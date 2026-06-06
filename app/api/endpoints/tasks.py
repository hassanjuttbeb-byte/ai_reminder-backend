# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, status
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.services.task_service import TaskService
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, summary="Create a new task")
def create_task(task_in: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Create a new task for the authenticated user.
    If a `due_date` and `reminder_minutes_before` are specified,
    this automatically schedules an email reminder notification.
    """
    return TaskService.create_task(db, task_in, user_id=current_user.id)

@router.get("/", response_model=List[TaskResponse], summary="List user's tasks")
def read_tasks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retrieve all tasks for the authenticated user sorted by due date and time.
    Supports pagination parameters.
    """
    return TaskService.get_tasks(db, user_id=current_user.id, skip=skip, limit=limit)

@router.get("/{id}", response_model=TaskResponse, summary="Get a task by ID")
def read_task(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retrieve a single task by ID (must belong to authenticated user).
    """
    task = TaskService.get_task(db, id, user_id=current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {id} not found."
        )
    return task

@router.put("/{id}", response_model=TaskResponse, summary="Update an existing task")
def update_task(id: int, task_in: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Update an existing task (must belong to authenticated user).
    If the task's due date, due time, or reminder configurations change,
    active scheduler jobs will be automatically updated or rescheduled.
    If `is_completed` is set to true, active reminder jobs will be cancelled.
    """
    updated_task = TaskService.update_task(db, id, task_in, user_id=current_user.id)
    if not updated_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {id} not found."
        )
    return updated_task

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a task")
def delete_task(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Deletes a task from the database (must belong to authenticated user).
    Any active scheduled reminder jobs for this task are automatically cancelled and removed.
    """
    success = TaskService.delete_task(db, id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {id} not found."
        )
    return
