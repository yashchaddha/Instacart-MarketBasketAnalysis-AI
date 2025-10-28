"""RAG service for orchestrated retrieval and generation."""
import logging
from typing import Dict, Any

from app.agents.orchestrator import chat_agent
from app.services.memory_service import memory_service

logger = logging.getLogger(__name__)


class RAGService:
    """Service for RAG operations."""
    
    def __init__(self):
        self.agent = chat_agent
        self.memory = memory_service
    
    def process_query(self, query: str, session_id: str) -> Dict[str, Any]:
        """Process a query using the agentic RAG pipeline."""
        try:
            logger.info(f"RAG processing query: {query}")
            
            # Process through agent
            result = self.agent.process_query(query, session_id)
            
            return result
            
        except Exception as e:
            logger.error(f"RAG processing failed: {e}")
            return {
                "response": "I apologize, but I encountered an error processing your query.",
                "error": True
            }
    
    def get_conversation_history(self, session_id: str, limit: int = 10) -> list:
        """Get conversation history."""
        return self.memory.get_history(session_id, limit)
    
    def clear_session(self, session_id: str) -> bool:
        """Clear conversation session."""
        return self.memory.clear_session(session_id)
    
    def cleanup_expired_sessions(self):
        """Cleanup expired sessions."""
        self.memory.cleanup()


# Global RAG service instance
rag_service = RAGService()

