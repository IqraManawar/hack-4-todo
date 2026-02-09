"""Chat schemas for request/response validation."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Schema for chat message request."""

    message: str = Field(min_length=1, max_length=2000)
    conversation_id: Optional[UUID] = None


class ChatResponse(BaseModel):
    """Schema for chat message response."""

    conversation_id: str
    content: str
    tool_calls: Optional[list[dict]] = None


class MessageResponse(BaseModel):
    """Schema for a single message in history."""

    id: str
    role: str
    content: Optional[str]
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    """Schema for chat history response."""

    conversation_id: Optional[str]
    messages: list[MessageResponse]


class ClearHistoryResponse(BaseModel):
    """Schema for clear history response."""

    success: bool
    message: str
