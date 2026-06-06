from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
import pytz
import logging
from datetime import datetime
from app.core.config import settings

logger = logging.getLogger("scheduler_service")

# Pakistan Standard Time timezone
PKT = pytz.timezone(settings.TIMEZONE)

def trigger_reminder(reminder_id: int):
    """
    Function triggered by APScheduler.
    Creates a temporary DB session, pulls reminder, checks task status, 
    and invokes email_service.
    """
    from app.core.database import SessionLocal
    from app.models.reminder import Reminder
    from app.models.task import Task
    from app.models.memory import Memory
    from app.services.email_service import EmailService

    db = SessionLocal()
    try:
        # Fetch the reminder record
        reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
        if not reminder:
            logger.warning(f"Reminder with ID {reminder_id} not found.")
            return
            
        if reminder.is_sent:
            logger.warning(f"Reminder with ID {reminder_id} has already been sent.")
            return

        # Fetch associated task
        task = db.query(Task).filter(Task.id == reminder.task_id).first()
        if not task:
            logger.warning(f"Task with ID {reminder.task_id} not found for reminder {reminder_id}.")
            return
            
        if task.is_completed:
            logger.info(f"Task '{task.title}' is completed. Skipping reminder notification.")
            return

        # Use the task-specific email when available
        to_email = task.email or settings.DEFAULT_REMINDER_EMAIL

        logger.info(f"Triggering reminder notification for task '{task.title}' to {to_email}")
        
        # Send email reminder with task details and agent display name
        success = EmailService.send_task_reminder(
            to_email=to_email,
            task_title=task.title,
            task_description=task.description or "",
            agent_name=settings.AGENT_NAME,
        )

        if success:
            reminder.is_sent = True
            db.commit()
            logger.info(f"Reminder {reminder_id} marked as sent.")
    except Exception as e:
        logger.error(f"Error executing scheduled reminder task for ID {reminder_id}: {str(e)}")
    finally:
        db.close()


class SchedulerService:
    scheduler = BackgroundScheduler(timezone=PKT)

    @classmethod
    def start(cls):
        """Starts the background scheduler loop."""
        if not cls.scheduler.running:
            cls.scheduler.start()
            logger.info("APScheduler BackgroundScheduler successfully started.")

    @classmethod
    def shutdown(cls):
        """Stops the background scheduler loop."""
        if cls.scheduler.running:
            cls.scheduler.shutdown()
            logger.info("APScheduler BackgroundScheduler shut down.")

    @classmethod
    def add_reminder_job(cls, reminder_id: int, run_time: datetime) -> str:
        """
        Adds or replaces a task reminder job on the scheduler.
        """
        job_id = f"reminder_{reminder_id}"
        
        # Remove job if it already exists to prevent duplicate execution
        if cls.scheduler.get_job(job_id):
            cls.scheduler.remove_job(job_id)
            
        # Ensure run_time is timezone-aware (PKT)
        if run_time.tzinfo is None:
            run_time = PKT.localize(run_time)

        cls.scheduler.add_job(
            trigger_reminder,
            "date",
            run_date=run_time,
            args=[reminder_id],
            id=job_id
        )
        logger.info(f"Scheduled reminder job '{job_id}' to run at {run_time} PKT")
        return job_id

    @classmethod
    def remove_reminder_job(cls, job_id: str):
        """Removes a job from the scheduler if it exists."""
        if not job_id:
            return
        if cls.scheduler.get_job(job_id):
            cls.scheduler.remove_job(job_id)
            logger.info(f"Successfully removed job '{job_id}' from scheduler.")

    @classmethod
    def load_pending_reminders(cls):
        """
        Loads and registers all active, future unsent reminders from SQLite 
        upon application boot.
        """
        from app.core.database import SessionLocal
        from app.models.reminder import Reminder

        db = SessionLocal()
        try:
            now = datetime.now(PKT)
            # Fetch active, unsent reminders in the future
            pending_reminders = db.query(Reminder).filter(
                Reminder.is_sent == False,
                Reminder.reminder_datetime > now
            ).all()

            for reminder in pending_reminders:
                cls.add_reminder_job(reminder.id, reminder.reminder_datetime)
            logger.info(f"Loaded and scheduled {len(pending_reminders)} future pending reminders from database.")
        except Exception as e:
            logger.error(f"Error loading pending reminders on startup: {str(e)}")
        finally:
            db.close()
