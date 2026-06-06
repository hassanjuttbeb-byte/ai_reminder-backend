from langchain_groq import ChatGroq
from app.core.config import settings

def get_llm(temperature: float = 0.0) -> ChatGroq:
    """
    Initializes and returns the ChatGroq model instance.
    Uses the model specified in the instructions: llama-3.3-70b-versatile.
    """
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY environment variable is not set. Please add it to your .env file.")
        
    return ChatGroq(
        groq_api_key=settings.GROQ_API_KEY,
        model_name="llama-3.3-70b-versatile",
        temperature=temperature
    )
