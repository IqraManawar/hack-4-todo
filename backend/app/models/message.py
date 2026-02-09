"""Message database model for chat history."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

from sqlmodel import SQLModel, Field, Relationship, Column
from sqlalchemy import Index, Text

if TYPE_CHECKING:
    from app.models.conversation import Conversation


class Message(SQLModel, table=True):
    """Message model for storing chat messages."""

    __tablename__ = "messages"
    __table_args__ = (
        # Composite index for efficient message retrieval by conversation and time
        Index("ix_messages_conversation_created", "conversation_id", "created_at"),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True, nullable=False)
    role: str = Field(max_length=20, nullable=False)  # user, assistant, tool
    content: Optional[str] = Field(default=None, sa_column=Column(Text))
    tool_calls: Optional[str] = Field(default=None, sa_column=Column(Text))  # JSON string
    tool_results: Optional[str] = Field(default=None, sa_column=Column(Text))  # JSON string
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationship back to conversation
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")
