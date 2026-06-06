from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from app.agent.llm import get_llm
from app.agent.state import AgentState

# Pydantic schemas for structured extraction based on intent
class TaskExtraction(BaseModel):
    title: str = Field(..., description="Extract the main subject or title of the task.")
    description: Optional[str] = Field(None, description="Extract any additional context or details.")
    date: Optional[str] = Field(None, description="Resolve the date of the task to YYYY-MM-DD. Use the current_time reference to compute relative terms (e.g., 'tomorrow', 'Friday', 'next Monday').")
    time: Optional[str] = Field(None, description="Resolve the time of the task to HH:MM:SS. Convert 12-hour format to 24-hour. (e.g., '3 PM' becomes '15:00:00', '9 AM' becomes '09:00:00').")
    reminder_minutes_before: Optional[int] = Field(
        None, 
        description="Extract the requested reminder offset in minutes (e.g., '15 minutes before' -> 15). "
                    "If the user asks for a reminder but does not specify a duration, default to 0. "
                    "If they mention a reminder like 'remind me tomorrow at 9 AM', it implies a reminder at the exact event time, so set this to 0. "
                    "If the user doesn't mention any reminder or scheduling requirement, leave as null."
    )

class CompleteTaskExtraction(BaseModel):
    task_id: Optional[int] = Field(None, description="The database integer ID of the task, if explicitly mentioned (e.g., 'task 5' -> 5).")
    task_title_query: Optional[str] = Field(None, description="Search terms or keywords to locate the task by title (e.g., 'call john' -> 'call john').")

class GoalExtraction(BaseModel):
    title: str = Field(..., description="The title of the goal.")
    description: Optional[str] = Field(None, description="Optional details or description of the goal.")
    target_date: Optional[str] = Field(None, description="Resolve target date to YYYY-MM-DD using the current_time reference.")

class MemoryExtraction(BaseModel):
    key: str = Field(..., description="Category key for the fact. Use 'email' if they specify an email, 'name' for name, 'preference' for preferences, 'habit' for habits. Keep key concise, lowercase, alphanumeric.")
    value: str = Field(..., description="The value of the fact to remember (e.g., 'client@gmail.com', 'Sarah', 'Prefers email alerts').")


def extract_node(state: AgentState) -> dict:
    """
    Selects the appropriate schema based on the detected intent and extracts structured parameters.
    Resolves relative date/time descriptions relative to state['current_time'].
    """
    intent = state.get("intent")
    user_input = state.get("user_input")
    current_time = state.get("current_time") or datetime.now().isoformat()
    
    # Format a human-readable day of week to assist LLM with relative resolution
    try:
        dt = datetime.fromisoformat(current_time)
        day_of_week = dt.strftime("%A")
        time_reference = f"{current_time} ({day_of_week})"
    except Exception:
        time_reference = current_time

    llm = get_llm(temperature=0.0)
    extracted_data = {}

    if intent == "create_task":
        structured_llm = llm.with_structured_output(TaskExtraction)
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert entity extraction assistant.\n"
                "Your objective is to extract task attributes from the user input.\n"
                "CRITICAL: The current server datetime is {current_time}. Use this to resolve relative time phrasing:\n"
                "- 'tomorrow' -> add 1 day to current date.\n"
                "- 'next Monday' -> find the date of the upcoming Monday.\n"
                "- 'Friday' -> find the date of the next Friday (if today is Friday, it could refer to today or next Friday depending on context, default to next Friday if time has passed, otherwise today).\n"
                "- 'remind me 15 minutes before' -> set reminder_minutes_before = 15.\n"
                "- 'remind me' -> set reminder_minutes_before = 0.\n\n"
                "Format dates as YYYY-MM-DD and times as HH:MM:SS."
            )),
            ("user", "Extract from: '{user_input}'")
        ])
        chain = prompt | structured_llm
        result = chain.invoke({"current_time": time_reference, "user_input": user_input})
        extracted_data = result.model_dump()

    elif intent == "complete_task":
        structured_llm = llm.with_structured_output(CompleteTaskExtraction)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Extract the task identifier or search keywords to identify the task to be marked completed."),
            ("user", "Extract from: '{user_input}'")
        ])
        chain = prompt | structured_llm
        result = chain.invoke({"user_input": user_input})
        extracted_data = result.model_dump()

    elif intent == "create_goal":
        structured_llm = llm.with_structured_output(GoalExtraction)
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "Extract the goal details.\n"
                "The current server datetime is {current_time}. Use this to resolve relative target dates (e.g., 'by Friday', 'end of month') to YYYY-MM-DD."
            )),
            ("user", "Extract from: '{user_input}'")
        ])
        chain = prompt | structured_llm
        result = chain.invoke({"current_time": time_reference, "user_input": user_input})
        extracted_data = result.model_dump()

    elif intent == "store_memory":
        structured_llm = llm.with_structured_output(MemoryExtraction)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Extract the key-value pair of the fact the user wants you to remember. e.g. email, user preferences, names, etc."),
            ("user", "Extract from: '{user_input}'")
        ])
        chain = prompt | structured_llm
        result = chain.invoke({"user_input": user_input})
        extracted_data = result.model_dump()

    return {"extracted_data": extracted_data}
