from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID, uuid4
import json

from sqlmodel import Field, SQLModel, Column
from sqlalchemy import JSON


class MessageRole(str, Enum):
    """Enumeration of valid message roles."""
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class MessageBase(SQLModel):
    """Base model for Message with common fields."""
    conversation_id: UUID
    role: MessageRole
    content: str = Field(max_length=4000)
    tool_calls: Optional[dict] = Field(sa_column=Column(JSON), default=None)
    tool_call_result: Optional[dict] = Field(sa_column=Column(JSON), default=None)


class Message(MessageBase, table=True):
    """
    Represents individual messages in a conversation with content,
    sender type (user/assistant), timestamp, and associated conversation_id.
    """
    __tablename__ = "messages"
    __table_args__ = {'extend_existing': True}

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class MessageCreate(MessageBase):
    """Model for creating a new message."""
    pass


class MessageRead(MessageBase):
    """Model for reading message data."""
    id: UUID
    timestamp: datetime