from langchain_core.prompts import ChatPromptTemplate
from app.agent.llm import get_llm
from app.agent.state import AgentState

def response_node(state: AgentState) -> dict:
    """
    Generates the final natural language markdown response back to the user,
    summarizing database additions, scheduling confirmations, memory updates, or list queries.
    """
    llm = get_llm(temperature=0.3)  # Low temp to keep it factual and helpful
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are the Response Generation Module of an AI Productivity Assistant.\n"
            "Your task is to write a helpful, friendly, and concise response to the user's request, "
            "summarizing the actions taken by the backend.\n\n"
            "Below is the exact execution context of the agent pipeline:\n"
            "- User Input: '{user_input}'\n"
            "- Server Time: {current_time}\n"
            "- Detected Intent: {intent}\n"
            "- Extracted Data: {extracted_data}\n"
            "- Database Operation Result: {db_result}\n"
            "- Scheduler Operation Result: {scheduler_result}\n"
            "- Stored User Memory (Facts): {memory_context}\n\n"
            "Writing Guidelines:\n"
            "1. Be direct, conversational, and user-centric.\n"
            "2. Confirm the success of actions (e.g. task created, reminder scheduled, task marked complete, goal created).\n"
            "3. State the exact dates, times, and reminder offsets whenever a task is created or updated. Make it clear when the reminder triggers.\n"
            "4. Format listings (tasks, goals) nicely using Markdown lists or tables. Use checkboxes (`[ ]` and `[x]`) for tasks.\n"
            "5. If a DB error or validation failure occurred, explain it clearly and politely.\n"
            "6. Keep responses under 3-4 sentences unless listing items."
        )),
        ("user", "Formulate the response.")
    ])
    
    chain = prompt | llm
    result = chain.invoke({
        "user_input": state["user_input"],
        "current_time": state.get("current_time"),
        "intent": state.get("intent"),
        "extracted_data": state.get("extracted_data"),
        "db_result": state.get("db_result"),
        "scheduler_result": state.get("scheduler_result"),
        "memory_context": state.get("memory_context") or "No memory stored yet."
    })
    
    return {"response": result.content}
