"""
Chat Service for Todo AI Chatbot

This module coordinates the chat functionality, including loading conversation history,
executing the agent, and saving messages to the database.
"""

from typing import Dict, Any, Optional
from uuid import UUID
from datetime import datetime
import sys
from pathlib import Path

# Add the backend directory to the path to ensure imports work
backend_dir = Path(__file__).parent.parent.parent.absolute()
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

try:
    from src.database import SessionDep
    from .todo_agents import TodoChatAgent
    from models.conversation import Conversation, ConversationCreate
    from models.message import Message, MessageCreate, MessageRole
except ImportError:
    try:
        from .database import SessionDep
        from .todo_agents import TodoChatAgent
        from .models.conversation import Conversation, ConversationCreate
        from .models.message import Message, MessageCreate, MessageRole
    except ImportError:
        from ..database import SessionDep
        from .todo_agents import TodoChatAgent
        from ..models.conversation import Conversation, ConversationCreate
        from ..models.message import Message, MessageCreate, MessageRole


class ChatService:
    """
    Service class that coordinates agent execution and manages conversation state.
    """

    def __init__(self, db_session: SessionDep):
        """
        Initialize the chat service with database session.

        Args:
            db_session: Database session dependency
        """
        self.db = db_session
        self.agent = TodoChatAgent(db_session)

    async def process_chat_message(self, user_id: str, message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a chat message by coordinating the agent and managing conversation state.

        Args:
            user_id: The ID of the authenticated user
            message: The user's message to process
            conversation_id: Optional conversation ID to continue existing conversation

        Returns:
            Dictionary with response and conversation details
        """
        # Get or create conversation
        conversation = await self._get_or_create_conversation(user_id, conversation_id)

        # Load conversation history for context
        conversation_history = await self._load_conversation_context(conversation.id, user_id)

        # Save the user's message to the conversation
        user_message = MessageCreate(
            conversation_id=conversation.id,
            role=MessageRole.USER,
            content=message
        )
        self.db.add(Message(**user_message.dict()))
        self.db.commit()

        # Process the message with the agent, providing conversation context
        result = await self.agent.process_message_with_tools(user_id, message, conversation_history)

        # Save the assistant's response to the conversation
        assistant_message = MessageCreate(
            conversation_id=conversation.id,
            role=MessageRole.ASSISTANT,
            content=result.get("response", ""),
            tool_calls=result.get("tool_calls", []),
            tool_call_result=result.get("tool_results", [])
        )
        self.db.add(Message(**assistant_message.dict()))
        self.db.commit()

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        self.db.add(conversation)
        self.db.commit()

        return {
            "response": result.get("response"),
            "conversation_id": str(conversation.id),
            "tool_calls": result.get("tool_calls", []),
            "tool_results": result.get("tool_results", []),
            "success": result.get("success", True)
        }

    async def _load_conversation_context(self, conversation_id: str, user_id: str) -> list:
        """
        Load conversation context for continuity.

        Args:
            conversation_id: The ID of the conversation
            user_id: The ID of the user (for validation)

        Returns:
            List of messages in the conversation for context
        """
        # Validate that the user owns this conversation
        conversation = self.db.get(Conversation, conversation_id)
        if not conversation or conversation.user_id != user_id:
            return []

        # Load messages from the conversation
        messages = (
            self.db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.timestamp.asc())
            .all()
        )

        # Convert to the format expected by the agent
        context_messages = []
        for msg in messages:
            context_messages.append({
                "role": msg.role.value,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
                "tool_calls": msg.tool_calls,
                "tool_call_result": msg.tool_call_result
            })

        return context_messages

    async def _get_or_create_conversation(self, user_id: str, conversation_id: Optional[str] = None):
        """
        Get an existing conversation or create a new one.

        Args:
            user_id: The ID of the user
            conversation_id: Optional conversation ID

        Returns:
            Conversation object
        """
        if conversation_id:
            # Try to get existing conversation
            conversation = self.db.get(Conversation, conversation_id)
            if conversation and conversation.user_id == user_id:
                return conversation

        # Create a new conversation
        conversation_data = ConversationCreate(user_id=user_id)
        conversation = Conversation(**conversation_data.dict())
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)

        return conversation

    async def get_conversation_history(self, user_id: str, conversation_id: str) -> Optional[list]:
        """
        Retrieve the history of messages for a specific conversation.

        Args:
            user_id: The ID of the user
            conversation_id: The ID of the conversation

        Returns:
            List of messages in the conversation, or None if not found
        """
        conversation = self.db.get(Conversation, conversation_id)

        if not conversation or conversation.user_id != user_id:
            return None

        messages = (
            self.db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.timestamp.asc())
            .all()
        )

        return [
            {
                "id": str(msg.id),
                "role": msg.role.value,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
                "tool_calls": msg.tool_calls,
                "tool_call_result": msg.tool_call_result
            }
            for msg in messages
        ]

    async def get_user_conversations(self, user_id: str) -> list:
        """
        Retrieve all conversations for a specific user.

        Args:
            user_id: The ID of the user

        Returns:
            List of user's conversations
        """
        conversations = (
            self.db.query(Conversation)
            .filter(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .all()
        )

        return [
            {
                "id": str(conv.id),
                "title": conv.title,
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat()
            }
            for conv in conversations
        ]

    async def cleanup_abandoned_conversations(self, days_old: int = 30) -> int:
        """
        Clean up conversations that haven't been updated in a specified number of days.

        Args:
            days_old: Number of days after which conversations are considered abandoned

        Returns:
            Number of conversations deleted
        """
        from datetime import datetime, timedelta
        import logging

        logger = logging.getLogger(__name__)

        cutoff_date = datetime.utcnow() - timedelta(days=days_old)

        # Find conversations older than the cutoff date
        old_conversations = (
            self.db.query(Conversation)
            .filter(Conversation.updated_at < cutoff_date)
            .all()
        )

        deleted_count = 0
        for conversation in old_conversations:
            # Delete associated messages first (due to foreign key constraint)
            self.db.query(Message).filter(Message.conversation_id == conversation.id).delete()

            # Then delete the conversation
            self.db.delete(conversation)
            deleted_count += 1

        if deleted_count > 0:
            self.db.commit()
            logger.info(f"Cleaned up {deleted_count} abandoned conversations older than {days_old} days")

        return deleted_count