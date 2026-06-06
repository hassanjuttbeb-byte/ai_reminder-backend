from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from app.agent.llm import get_llm
from app.agent.state import AgentState

class IntentClassification(BaseModel):
    intent: str = Field(
        ...,
        description="The detected intent. Must be strictly one of: 'create_task', 'complete_task', 'list_tasks', 'create_goal', 'list_goals', 'store_memory', 'general_chat'"
    )
    rationale: str = Field(..., description="Brief rationale for the classification")

def intent_node(state: AgentState) -> dict:
    """
    Analyzes the user's input and classifies it into one of seven distinct intents.
    Passes memory context to aid in detection when user refers to stored settings or preferences.
    """
    llm = get_llm(temperature=0.0)
    structured_llm = llm.with_structured_output(IntentClassification)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are the Intent Detection Module for an AI Productivity Assistant.\n"
            "Analyze the user's input and classify their intent into exactly one of these categories:\n"
            "1. 'create_task': Add, schedule, or remind the user about a task, event, class, meeting, appointment, habit, or general to-do item.\n"
            "   Examples: 'Remind me to buy milk', 'Client meeting tomorrow at 3 PM', 'Doctor appointment next Monday', 'I have a class at 9 AM tomorrow'.\n"
            "2. 'complete_task': Mark a task as done, completed, finished, or resolved.\n"
            "   Examples: 'Task 5 is done', 'Finish calling mom', 'I completed my homework', 'Mark task buy milk as completed'.\n"
            "3. 'list_tasks': View, show, query, or check task list.\n"
            "   Examples: 'What tasks do I have?', 'Show my to-do list', 'List my tasks for today'.\n"
            "4. 'create_goal': Set a high-level goal, milestone, or objective.\n"
            "   Examples: 'My goal is to read 3 books this month', 'Add a goal to lose 5kg by July'.\n"
            "5. 'list_goals': View, show, or check active goals.\n"
            "   Examples: 'What are my goals?', 'Show goals'.\n"
            "6. 'store_memory': Save a personal detail, preference, user email, name, or fact into memory.\n"
            "   Examples: 'My email is client@gmail.com', 'Remember that my manager's name is Sarah', 'Store my office hours: 9-5'.\n"
            "7. 'general_chat': Standard greetings, jokes, queries about capabilities, or generic conversation.\n"
            "   Examples: 'Hi', 'Who are you?', 'Thanks!', 'What is the weather like?'.\n\n"
            "Below is the current context stored in user memory for background:\n"
            "{memory_context}"
        )),
        ("user", "Classify this message: '{user_input}'")
    ])
    
    chain = prompt | structured_llm
    result = chain.invoke({
        "user_input": state["user_input"],
        "memory_context": state.get("memory_context") or "No memory stored yet."
    })
    
    return {"intent": result.intent}
