"""Pydantic schemas for API requests and responses."""
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single chat message."""
    role: str = Field(..., description="Role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str = Field(..., description="User's message")
    session_id: str = Field(..., description="Conversation session ID")
    include_history: bool = Field(True, description="Include conversation history")
    stream: bool = Field(False, description="Stream response")


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str = Field(..., description="AI response")
    session_id: str = Field(..., description="Session ID")
    query_type: Optional[str] = Field(None, description="Detected query type")
    data: Optional[Dict[str, Any]] = Field(None, description="Additional data")
    suggestions: Optional[List[str]] = Field(None, description="Follow-up suggestions")
    timestamp: datetime = Field(default_factory=datetime.now)


class InsightData(BaseModel):
    """Data structure for insights."""
    title: str
    value: Any
    description: Optional[str] = None
    visualization_type: Optional[str] = None  # 'chart', 'table', 'text'


class ToolResult(BaseModel):
    """Result from a tool execution."""
    tool_name: str
    success: bool
    data: Any
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    database: bool
    timestamp: datetime = Field(default_factory=datetime.now)

