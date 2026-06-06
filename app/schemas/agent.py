from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ChatRequest(BaseModel):
    message: str = Field(..., description="Natural language input from the user")

class ChatResponse(BaseModel):
    response: str = Field(..., description="The agent's reply")
    intent: Optional[str] = Field(None, description="Detected user intent")
    extracted_data: Optional[Dict[str, Any]] = Field(None, description="Entities extracted from prompt")
    db_result: Optional[Dict[str, Any]] = Field(None, description="Database operation outcome details")
    scheduler_result: Optional[Dict[str, Any]] = Field(None, description="Scheduler operation outcome details")
