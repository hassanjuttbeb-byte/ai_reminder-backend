import logging
from app.agent.state import AgentState
from app.services.scheduler_service import SchedulerService

logger = logging.getLogger("scheduler_action")

def scheduler_action_node(state: AgentState) -> dict:
    """
    Scheduler Action Node in the LangGraph workflow.
    Verifies that required APScheduler jobs are scheduled (for new tasks) 
    or cancelled (for completed tasks).
    Records outcomes in state['scheduler_result'].
    """
    db_result = state.get("db_result") or {}
    intent = state.get("intent")
    scheduler_result = {"success": True, "action": "none"}

    # If the database operation failed, do not proceed with scheduling
    if not db_result.get("success", False):
        return {
            "scheduler_result": {
                "success": False, 
                "error": "DB action failed, skipping scheduler action."
            }
        }

    if intent == "create_task":
        reminder = db_result.get("reminder")
        if reminder:
            job_id = reminder.get("job_id")
            # Verify the job exists in APScheduler active jobs
            job = SchedulerService.scheduler.get_job(job_id) if job_id else None
            
            if job:
                scheduler_result = {
                    "success": True,
                    "action": "scheduled_reminder",
                    "job_id": job_id,
                    "run_time": reminder.get("reminder_datetime"),
                    "status": "active"
                }
                logger.info(f"Verified active scheduled job: {job_id}")
            else:
                scheduler_result = {
                    "success": False,
                    "action": "scheduled_reminder",
                    "error": f"Job '{job_id}' is not active in scheduler."
                }
                logger.warning(f"Job '{job_id}' was expected in APScheduler but was not found.")
        else:
            scheduler_result = {
                "success": True,
                "action": "no_reminder_needed",
                "status": "none"
            }
            
    elif intent == "complete_task":
        # Check that scheduled reminder jobs for the completed task are removed
        task_id = db_result.get("task_id")
        job_id = f"reminder_{task_id}"
        
        # Verify the job is removed from APScheduler active list
        job = SchedulerService.scheduler.get_job(job_id)
        if not job:
            scheduler_result = {
                "success": True,
                "action": "cancelled_reminder",
                "task_id": task_id,
                "status": "inactive"
            }
        else:
            # Force remove if it's somehow still present
            SchedulerService.remove_reminder_job(job_id)
            scheduler_result = {
                "success": True,
                "action": "force_cancelled_reminder",
                "task_id": task_id,
                "status": "inactive"
            }
            logger.info(f"Forced cancellation of active job {job_id} for completed task {task_id}.")

    return {"scheduler_result": scheduler_result}
