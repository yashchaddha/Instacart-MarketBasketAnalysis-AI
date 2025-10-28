"""Chat API endpoints."""
import logging
from typing import List
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import json

from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import rag_service
from app.database import db_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/query", response_model=ChatResponse)
async def query_chatbot(request: ChatRequest):
    """
    Process a chat query using the agentic RAG system.
    
    Args:
        request: Chat request with message and session_id
        
    Returns:
        Chat response with AI-generated answer
    """
    try:
        logger.info(f"Received chat query from session {request.session_id}")
        
        # Process query through RAG service
        result = rag_service.process_query(request.message, request.session_id)
        
        if result.get("error"):
            raise HTTPException(status_code=500, detail="Query processing failed")
        
        # Build response
        response = ChatResponse(
            response=result["response"],
            session_id=request.session_id,
            query_type=result.get("intent"),
            data=result.get("data"),
            suggestions=result.get("suggestions", [])
        )
        
        logger.info(f"Successfully processed query for session {request.session_id}")
        return response
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{session_id}")
async def get_conversation_history(session_id: str, limit: int = 10):
    """Get conversation history for a session."""
    try:
        history = rag_service.get_conversation_history(session_id, limit)
        return {"session_id": session_id, "history": history}
    except Exception as e:
        logger.error(f"Failed to get history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history/{session_id}")
async def clear_conversation_history(session_id: str):
    """Clear conversation history for a session."""
    try:
        success = rag_service.clear_session(session_id)
        return {"session_id": session_id, "cleared": success}
    except Exception as e:
        logger.error(f"Failed to clear history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions")
async def list_sessions():
    """List all active sessions."""
    try:
        # This would need to be implemented in memory_service
        return {"message": "Session listing not yet implemented"}
    except Exception as e:
        logger.error(f"Failed to list sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Check service health."""
    try:
        db_healthy = db_manager.health_check()
        
        status = "healthy" if db_healthy else "degraded"
        
        return {
            "status": status,
            "database": db_healthy,
            "service": "chat"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "database": False,
            "error": str(e)
        }

