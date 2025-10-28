"""Conversation memory management."""
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import deque
import json


@dataclass
class ConversationState:
    """Represents a conversation session."""
    session_id: str
    messages: deque = field(default_factory=lambda: deque(maxlen=50))
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)
    
    def add_message(self, role: str, content: str):
        """Add a message to the conversation."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        self.updated_at = datetime.now()
    
    def get_history(self, limit: int = 10) -> List[Dict]:
        """Get conversation history."""
        return list(self.messages)[-limit:]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "session_id": self.session_id,
            "messages": list(self.messages),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "context": self.context
        }


class MemoryStore:
    """In-memory store for conversation sessions."""
    
    def __init__(self, ttl: int = 3600):
        """Initialize memory store.
        
        Args:
            ttl: Time to live in seconds for sessions
        """
        self.sessions: Dict[str, ConversationState] = {}
        self.ttl = ttl
    
    def get_session(self, session_id: str) -> Optional[ConversationState]:
        """Get a conversation session."""
        if session_id in self.sessions:
            self.sessions[session_id].updated_at = datetime.now()
            return self.sessions[session_id]
        return None
    
    def create_session(self, session_id: str) -> ConversationState:
        """Create a new conversation session."""
        session = ConversationState(session_id=session_id)
        self.sessions[session_id] = session
        return session
    
    def get_or_create_session(self, session_id: str) -> ConversationState:
        """Get existing session or create a new one."""
        session = self.get_session(session_id)
        if not session:
            session = self.create_session(session_id)
        return session
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def cleanup_expired(self):
        """Remove expired sessions."""
        now = datetime.now()
        expired = []
        for session_id, session in self.sessions.items():
            if (now - session.updated_at).total_seconds() > self.ttl:
                expired.append(session_id)
        
        for session_id in expired:
            del self.sessions[session_id]
    
    def get_all_sessions(self) -> List[str]:
        """Get all active session IDs."""
        return list(self.sessions.keys())


# Global memory store instance
memory_store = MemoryStore()

