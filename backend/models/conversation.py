from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class ConversationBase(SQLModel):
    """Base model for Conversation with common fields."""
    user_id: UUID
    title: Optional[str] = Field(default="New Conversation", max_length=100)


class Conversation(ConversationBase, table=True):
    """
    Represents a user's chat session with metadata including user_id,
    creation timestamp, and last activity.
    """
    __tablename__ = "conversations"
    __table_args__ = {'extend_existing': True}

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship with user will be established through foreign key constraint
    # with the users table managed by Better Auth


class ConversationCreate(ConversationBase):
    """Model for creating a new conversation."""
    pass


class ConversationRead(ConversationBase):
    """Model for reading conversation data."""
    id: UUID
    created_at: datetime
    updated_at: datetime