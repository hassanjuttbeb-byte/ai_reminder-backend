from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes.intent import intent_node
from app.agent.nodes.extract import extract_node
from app.agent.nodes.db_action import db_action_node
from app.agent.nodes.scheduler_action import scheduler_action_node
from app.agent.nodes.response import response_node

def create_agent_graph():
    """
    Creates and compiles the LangGraph StateGraph workflow.
    Ensures sequential execution: 
    Intent Detection -> Information Extraction -> Database Action -> Scheduler Action -> Response.
    """
    # Initialize the state graph
    workflow = StateGraph(AgentState)
    
    # Register workflow nodes
    workflow.add_node("intent", intent_node)
    workflow.add_node("extract", extract_node)
    workflow.add_node("db_action", db_action_node)
    workflow.add_node("scheduler_action", scheduler_action_node)
    workflow.add_node("response", response_node)
    
    # Set the starting node
    workflow.set_entry_point("intent")
    
    # Define linear execution edges
    workflow.add_edge("intent", "extract")
    workflow.add_edge("extract", "db_action")
    workflow.add_edge("db_action", "scheduler_action")
    workflow.add_edge("scheduler_action", "response")
    workflow.add_edge("response", END)
    
    # Compile and return the application runnable
    return workflow.compile()

# Compile standard workflow app instance
agent_graph = create_agent_graph()
