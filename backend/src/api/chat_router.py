"""
Chat Router for Todo AI Chatbot

This module implements the chat endpoint that handles natural language
requests from the frontend and returns AI responses with tool call results.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any, Optional
from uuid import UUID
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
import sys
from pathlib import Path

# Add the backend directory to the path to ensure imports work
backend_dir = Path(__file__).parent.parent.parent.absolute()
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

try:
    from src.database import SessionDep
    from src.services.chat_service import ChatService
except ImportError:
    try:
        from .database import SessionDep
        from .services.chat_service import ChatService
    except ImportError:
        from ..database import SessionDep
        from ..services.chat_service import ChatService

from pydantic import BaseModel

# Initialize rate limiter for this router
limiter = Limiter(key_func=get_remote_address)


# Request models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


# Response models
class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    tool_calls: list = []
    tool_results: list = []


router = APIRouter(prefix="/api/{user_id}", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
@limiter.limit("10/minute")  # Limit to 10 requests per minute per IP
async def chat_endpoint(
    user_id: str,
    request: ChatRequest,
    db_session: SessionDep = Depends(SessionDep)
) -> ChatResponse:
    """
    Process a natural language message and return AI response with tool call results.

    Args:
        user_id: The ID of the authenticated user (from path)
        request: The chat request containing the message and optional conversation ID
        db_session: Database session dependency

    Returns:
        ChatResponse with AI response and tool call information
    """
    try:
        # Initialize chat service
        chat_service = ChatService(db_session)

        # Process the chat message
        result = await chat_service.process_chat_message(
            user_id=user_id,
            message=request.message,
            conversation_id=request.conversation_id
        )

        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "An error occurred processing your request")
            )

        return ChatResponse(
            response=result["response"],
            conversation_id=result["conversation_id"],
            tool_calls=result.get("tool_calls", []),
            tool_results=result.get("tool_results", [])
        )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log the error (in a real app, use proper logging)
        print(f"Error in chat endpoint: {str(e)}")

        # Raise HTTP exception for internal server error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while processing your request"
        )


@router.get("/conversations")
async def get_user_conversations(
    user_id: str,
    db_session: SessionDep = Depends(SessionDep)
) -> Dict[str, Any]:
    """
    Get all conversations for a user.

    Args:
        user_id: The ID of the authenticated user (from path)
        db_session: Database session dependency

    Returns:
        Dictionary with user's conversations
    """
    try:
        chat_service = ChatService(db_session)
        conversations = await chat_service.get_user_conversations(user_id)
        return {"conversations": conversations}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred retrieving conversations"
        )


@router.get("/conversations/{conversation_id}")
async def get_conversation_history(
    user_id: str,
    conversation_id: str,
    db_session: SessionDep = Depends(SessionDep)
) -> Dict[str, Any]:
    """
    Get the history of a specific conversation.

    Args:
        user_id: The ID of the authenticated user (from path)
        conversation_id: The ID of the conversation to retrieve
        db_session: Database session dependency

    Returns:
        Dictionary with conversation history
    """
    try:
        chat_service = ChatService(db_session)
        history = await chat_service.get_conversation_history(user_id, conversation_id)

        if history is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or access denied"
            )

        return {"history": history}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred retrieving conversation history"
        )


@router.delete("/cleanup")
async def cleanup_conversations(
    days_old: int = 30,
    db_session: SessionDep = Depends(SessionDep)
) -> Dict[str, Any]:
    """
    Clean up abandoned conversations that haven't been updated in the specified number of days.

    Args:
        days_old: Number of days after which conversations are considered abandoned
        db_session: Database session dependency

    Returns:
        Dictionary with cleanup statistics
    """
    try:
        chat_service = ChatService(db_session)
        deleted_count = await chat_service.cleanup_abandoned_conversations(days_old)

        return {
            "message": f"Cleanup completed. Deleted {deleted_count} abandoned conversations.",
            "deleted_count": deleted_count,
            "days_old": days_old
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during cleanup"
        )