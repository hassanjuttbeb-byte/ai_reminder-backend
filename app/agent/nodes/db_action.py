from datetime import date, time
import logging
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.task import Task
from app.services.task_service import TaskService
from app.services.goal_service import GoalService
from app.services.memory_service import MemoryService
from app.schemas.task import TaskCreate
from app.schemas.goal import GoalCreate
from app.agent.state import AgentState

logger = logging.getLogger("db_action")

def db_action_node(state: AgentState) -> dict:
    """
    Performs database actions corresponding to the detected intent.
    Interacts with TaskService, GoalService, and MemoryService using SQLAlchemy.
    Saves details of the DB operation in state['db_result'].
    """
    intent = state.get("intent")
    data = state.get("extracted_data") or {}
    user_id = state.get("user_id")
    
    db: Session = SessionLocal()
    db_result = {"success": False, "intent": intent}
    
    try:
        # Load all memories to provide as context in all cases
        memories = MemoryService.get_all_memories(db, user_id=user_id)
        db_result["user_memories"] = memories

        if intent == "create_task":
            due_date = None
            if data.get("date"):
                due_date = date.fromisoformat(data["date"])
                
            due_time = None
            if data.get("time"):
                due_time = time.fromisoformat(data["time"])
                
            task_in = TaskCreate(
                title=data["title"],
                description=data.get("description"),
                due_date=due_date,
                due_time=due_time,
                reminder_minutes_before=data.get("reminder_minutes_before")
            )
            
            task = TaskService.create_task(db, task_in, user_id=user_id)
            
            # Check if a reminder was created and get its details
            reminder_details = None
            if task.reminders:
                # Find the unsent reminder
                unsent = [r for r in task.reminders if not r.is_sent]
                if unsent:
                    reminder_details = {
                        "reminder_id": unsent[0].id,
                        "reminder_datetime": unsent[0].reminder_datetime.isoformat(),
                        "job_id": unsent[0].job_id
                    }

            db_result.update({
                "success": True,
                "task_id": task.id,
                "title": task.title,
                "description": task.description,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "due_time": task.due_time.isoformat() if task.due_time else None,
                "is_completed": task.is_completed,
                "reminder": reminder_details
            })

        elif intent == "complete_task":
            task_id = data.get("task_id")
            query = data.get("task_title_query")
            task = None
            
            if task_id:
                task = TaskService.complete_task(db, task_id, user_id=user_id)
            elif query:
                # Fuzzy keyword match by title
                matched_tasks = db.query(Task).filter(
                    Task.title.like(f"%{query}%"),
                    Task.is_completed == False,
                    Task.user_id == user_id
                ).all()
                if matched_tasks:
                    task = TaskService.complete_task(db, matched_tasks[0].id, user_id=user_id)

            if task:
                db_result.update({
                    "success": True,
                    "task_id": task.id,
                    "title": task.title,
                    "is_completed": task.is_completed
                })
            else:
                db_result.update({
                    "success": False,
                    "error": f"No active task found matching target details: ID={task_id}, Query='{query}'"
                })

        elif intent == "list_tasks":
            # Return active tasks first, followed by completed tasks
            tasks = TaskService.get_tasks(db, user_id=user_id)
            tasks_list = []
            for t in tasks:
                rem_list = []
                for r in t.reminders:
                    rem_list.append({
                        "datetime": r.reminder_datetime.isoformat(),
                        "is_sent": r.is_sent
                    })
                tasks_list.append({
                    "id": t.id,
                    "title": t.title,
                    "due_date": t.due_date.isoformat() if t.due_date else None,
                    "due_time": t.due_time.isoformat() if t.due_time else None,
                    "is_completed": t.is_completed,
                    "reminders": rem_list
                })
            
            db_result.update({
                "success": True,
                "tasks": tasks_list
            })

        elif intent == "create_goal":
            target_date = None
            if data.get("target_date"):
                target_date = date.fromisoformat(data["target_date"])
                
            goal_in = GoalCreate(
                title=data["title"],
                description=data.get("description"),
                target_date=target_date
            )
            
            goal = GoalService.create_goal(db, goal_in, user_id=user_id)
            db_result.update({
                "success": True,
                "goal_id": goal.id,
                "title": goal.title,
                "target_date": goal.target_date.isoformat() if goal.target_date else None,
                "is_completed": goal.is_completed
            })

        elif intent == "list_goals":
            goals = GoalService.get_goals(db, user_id=user_id)
            goals_list = [{
                "id": g.id,
                "title": g.title,
                "target_date": g.target_date.isoformat() if g.target_date else None,
                "is_completed": g.is_completed
            } for g in goals]
            
            db_result.update({
                "success": True,
                "goals": goals_list
            })

        elif intent == "store_memory":
            key = data.get("key")
            val = data.get("value")
            
            if key and val:
                memory_record = MemoryService.store_memory(db, key, val, user_id=user_id)
                db_result.update({
                    "success": True,
                    "key": memory_record.key,
                    "value": memory_record.value
                })
            else:
                db_result.update({
                    "success": False,
                    "error": "Memory key or value missing in extraction."
                })

        elif intent == "general_chat":
            db_result.update({
                "success": True,
                "message": "Loaded memory context for general conversation."
            })

    except Exception as e:
        logger.error(f"Error in DB action node: {str(e)}")
        db_result.update({
            "success": False,
            "error": str(e)
        })
    finally:
        db.close()

    return {"db_result": db_result}
