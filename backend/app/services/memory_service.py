"""Memory service for conversation management."""
import logging
from typing import List, Dict, Optional
from app.models.memory import memory_store, ConversationState
from app.config import settings

logger = logging.getLogger(__name__)


class MemoryService:
    """Service for managing conversation memory."""
    
    def __init__(self):
        self.store = memory_store
        self.max_history = settings.MAX_CONVERSATION_HISTORY
    
    def get_session(self, session_id: str) -> ConversationState:
        """Get or create a conversation session."""
        return self.store.get_or_create_session(session_id)
    
    def add_message(self, session_id: str, role: str, content: str):
        """Add a message to the conversation."""
        session = self.get_session(session_id)
        session.add_message(role, content)
        logger.debug(f"Added message to session {session_id}")
    
    def get_history(self, session_id: str, limit: int = 10) -> List[Dict]:
        """Get conversation history."""
        session = self.get_session(session_id)
        return session.get_history(limit=min(limit, self.max_history))
    
    def get_context(self, session_id: str) -> Dict:
        """Get conversation context."""
        session = self.get_session(session_id)
        return session.context
    
    def update_context(self, session_id: str, context: Dict):
        """Update conversation context."""
        session = self.get_session(session_id)
        session.context.update(context)
    
    def format_history_for_llm(self, session_id: str) -> List[Dict]:
        """Format history for LLM consumption."""
        history = self.get_history(session_id)
        formatted = []
        for msg in history:
            # Convert to chat format expected by OpenAI
            formatted.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        return formatted
    
    def clear_session(self, session_id: str):
        """Clear a session."""
        return self.store.delete_session(session_id)
    
    def cleanup(self):
        """Cleanup expired sessions."""
        self.store.cleanup_expired()


# Global memory service instance
memory_service = MemoryService()

