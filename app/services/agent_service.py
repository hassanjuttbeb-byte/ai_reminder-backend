from sqlalchemy.orm import Session
from datetime import datetime
import logging
import pytz

from app.agent.graph import agent_graph
from app.services.memory_service import MemoryService
from app.core.config import settings

logger = logging.getLogger("agent_service")

# Pakistani timezone
PKT = pytz.timezone(settings.TIMEZONE)

class AgentService:
    @staticmethod
    def run_agent(db: Session, message: str, user_id: int | None = None) -> dict:
        """
        Gathers memory context, initializes LangGraph state, and runs the agent pipeline.
        Returns the final compiled agent state dictionary.
        """
        # Fetch current memory facts to inject into graph initial state
        memories = MemoryService.get_all_memories(db, user_id=user_id)
        if memories:
            memory_list = [f"- {key}: {value}" for key, value in memories.items()]
            memory_str = "\n".join(memory_list)
        else:
            memory_str = "No personal details or preferences stored in memory yet."

        # Use Pakistan Standard Time (UTC+5) so LLM resolves dates correctly
        now_pkt = datetime.now(PKT)

        initial_state = {
            "user_input": message,
            "current_time": now_pkt.isoformat(),
            "intent": None,
            "extracted_data": None,
            "db_result": None,
            "scheduler_result": None,
            "response": None,
            "memory_context": memory_str,
            "user_id": user_id
        }

        logger.info(f"Running LangGraph agent workflow with input: '{message}'")
        final_state = agent_graph.invoke(initial_state)
        logger.info(f"LangGraph execution finished. Detected Intent: {final_state.get('intent')}")
        
        return final_state
