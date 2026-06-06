from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.api.deps import get_current_user
from app.schemas.agent import ChatRequest, ChatResponse
from app.services.agent_service import AgentService

router = APIRouter()

@router.post("/chat", response_model=ChatResponse, summary="Chat with the AI Productivity Agent")
def agent_chat(payload: ChatRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Submits a natural language query to the AI Productivity Agent.
    The agent uses a LangGraph workflow:
    `User Input -> Intent Detection -> Information Extraction -> Database Action -> Scheduler Action -> Response`.
    
    Examples:
    - "My email is test@example.com"
    - "Doctor appointment next Monday at 10 AM"
    - "Remind me to finish AI project by Friday"
    - "I completed task 2"
    - "Show my tasks"
    - "What is my goal?"
    """
    try:
        # Execute the LangGraph pipeline with user context
        result_state = AgentService.run_agent(db, payload.message, user_id=current_user.id)
        
        # Map the compiled state properties to a validated ChatResponse
        return ChatResponse(
            response=result_state.get("response") or "No response generated.",
            intent=result_state.get("intent"),
            extracted_data=result_state.get("extracted_data"),
            db_result=result_state.get("db_result"),
            scheduler_result=result_state.get("scheduler_result")
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent execution encountered an error: {str(e)}"
        )
