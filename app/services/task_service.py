from sqlalchemy.orm import Session
from datetime import datetime, timedelta, time
from typing import List, Optional
import logging
import pytz

from app.models.task import Task
from app.models.reminder import Reminder
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.scheduler_service import SchedulerService
from app.core.config import settings

logger = logging.getLogger("task_service")

# Pakistan Standard Time
PKT = pytz.timezone(settings.TIMEZONE)

class TaskService:
    @staticmethod
    def get_task(db: Session, task_id: int, user_id: int | None = None) -> Optional[Task]:
        """Fetch a single task by its database ID (optionally filtered by user)."""
        query = db.query(Task).filter(Task.id == task_id)
        if user_id is not None:
            query = query.filter(Task.user_id == user_id)
        return query.first()

    @staticmethod
    def get_tasks(db: Session, user_id: int | None = None, skip: int = 0, limit: int = 100) -> List[Task]:
        """Fetch a list of tasks with pagination (optionally filtered by user)."""
        query = db.query(Task)
        if user_id is not None:
            query = query.filter(Task.user_id == user_id)
        return query.order_by(Task.due_date.asc(), Task.due_time.asc()).offset(skip).limit(limit).all()

    @classmethod
    def create_task(cls, db: Session, task_in: TaskCreate, user_id: int | None = None) -> Task:
        """
        Creates a Task in the database for the specified user.
        If reminder preferences are provided and due date is present, 
        creates and registers a reminder job.
        """
        # Create Task database record
        db_task = Task(
            user_id=user_id,
            title=task_in.title,
            description=task_in.description,
            due_date=task_in.due_date,
            due_time=task_in.due_time,
            email=task_in.email,
            is_completed=False
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)

        # Set up reminder if requested
        if task_in.due_date and task_in.reminder_minutes_before is not None:
            cls._schedule_reminder(db, db_task, task_in.reminder_minutes_before)

        return db_task

    @classmethod
    def update_task(cls, db: Session, task_id: int, task_in: TaskUpdate, user_id: int | None = None) -> Optional[Task]:
        """
        Updates a task (must belong to user if user_id provided).
        If due datetime or reminder configuration changes,
        unschedules the old reminder job and schedules a new one.
        """
        query = db.query(Task).filter(Task.id == task_id)
        if user_id is not None:
            query = query.filter(Task.user_id == user_id)
        db_task = query.first()
        if not db_task:
            return None

        # Update task fields
        update_data = task_in.model_dump(exclude_unset=True)
        
        # Track if we need to reschedule the reminder
        reschedule_reminder = False
        reminder_minutes = None
        
        if "reminder_minutes_before" in update_data:
            reschedule_reminder = True
            reminder_minutes = update_data.pop("reminder_minutes_before")
        if "due_date" in update_data or "due_time" in update_data:
            reschedule_reminder = True

        for key, value in update_data.items():
            setattr(db_task, key, value)
        
        db.commit()
        db.refresh(db_task)

        # Handle completions: cancel any pending reminders
        if db_task.is_completed:
            for reminder in db_task.reminders:
                if not reminder.is_sent and reminder.job_id:
                    SchedulerService.remove_reminder_job(reminder.job_id)
                    reminder.job_id = None
            db.commit()
            db.refresh(db_task)
            return db_task

        # Handle rescheduling of reminder
        if reschedule_reminder:
            # First, clean up any existing unsent reminders
            for reminder in db_task.reminders:
                if not reminder.is_sent and reminder.job_id:
                    SchedulerService.remove_reminder_job(reminder.job_id)
                    db.delete(reminder)
            db.commit()
            db.refresh(db_task)

            # If reminder_minutes is not provided in update, use a default of 0 if we still have a due_date
            if reminder_minutes is None:
                # If there was a previous reminder, we could extract its offset, but for simplicity let's default to 0
                reminder_minutes = 0

            # Schedule new reminder if we have a due date
            if db_task.due_date:
                cls._schedule_reminder(db, db_task, reminder_minutes)

        return db_task

    @classmethod
    def delete_task(cls, db: Session, task_id: int, user_id: int | None = None) -> bool:
        """
        Deletes a task and cancels all associated scheduled reminder jobs (must belong to user if user_id provided).
        """
        query = db.query(Task).filter(Task.id == task_id)
        if user_id is not None:
            query = query.filter(Task.user_id == user_id)
        db_task = query.first()
        if not db_task:
            return False

        # Cancel any active scheduled jobs
        for reminder in db_task.reminders:
            if reminder.job_id:
                SchedulerService.remove_reminder_job(reminder.job_id)

        db.delete(db_task)
        db.commit()
        return True

    @classmethod
    def complete_task(cls, db: Session, task_id: int, user_id: int | None = None) -> Optional[Task]:
        """Marks a task as completed and cancels any unsent reminder jobs."""
        query = db.query(Task).filter(Task.id == task_id)
        if user_id is not None:
            query = query.filter(Task.user_id == user_id)
        db_task = query.first()
        if not db_task:
            return None
        
        db_task.is_completed = True
        
        # Unschedule all pending reminders
        for reminder in db_task.reminders:
            if not reminder.is_sent and reminder.job_id:
                SchedulerService.remove_reminder_job(reminder.job_id)
                reminder.job_id = None
                
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def _schedule_reminder(db: Session, task: Task, minutes_before: int):
        """Helper method to calculate, create, and schedule a reminder using PKT."""
        due_time = task.due_time or time(9, 0, 0)  # Default to 9:00 AM if no time is provided
        # Combine date+time as naive, then localize to Pakistan timezone
        due_datetime_naive = datetime.combine(task.due_date, due_time)
        due_datetime = PKT.localize(due_datetime_naive)

        reminder_time = due_datetime - timedelta(minutes=minutes_before)

        # If the computed reminder time is in the past, adjust it to trigger 5 seconds from now
        now = datetime.now(PKT)
        if reminder_time <= now:
            reminder_time = now + timedelta(seconds=5)
            logger.warning(
                f"Calculated reminder time {reminder_time} for task '{task.title}' was in the past (PKT). "
                "Rescheduling to trigger in 5 seconds."
            )

        # Create database record for the reminder
        db_reminder = Reminder(
            task_id=task.id,
            reminder_datetime=reminder_time,
            is_sent=False
        )
        db.add(db_reminder)
        db.commit()
        db.refresh(db_reminder)

        # Schedule the job via APScheduler
        job_id = SchedulerService.add_reminder_job(db_reminder.id, reminder_time)
        
        # Save the job ID on the reminder record
        db_reminder.job_id = job_id
        db.commit()
        db.refresh(task)
