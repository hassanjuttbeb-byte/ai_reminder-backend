from typing import TypedDict, Optional, Dict, Any

class AgentState(TypedDict):
    user_input: str
    current_time: str  # Server current time (ISO-like string) passed to resolve relative date/time descriptions
    intent: Optional[str]  # e.g., create_task, complete_task, list_tasks, create_goal, list_goals, store_memory, general_chat
    extracted_data: Optional[Dict[str, Any]]  # Extracted parameters like title, date, time, reminder offsets, keys/values
    db_result: Optional[Dict[str, Any]]  # Outcome of DB operations (ids, titles, success indicator)
    scheduler_result: Optional[Dict[str, Any]]  # Outcome of reminder scheduling (job_id, run_time, status)
    response: Optional[str]  # The final generated markdown response to the user
    memory_context: Optional[str]  # Concatenated facts retrieved from memory table for context
