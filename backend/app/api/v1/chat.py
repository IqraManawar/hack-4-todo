"""Chat API endpoints for AI-powered task management."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse

from app.api.deps import CurrentUser, DatabaseSession
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse,
    ClearHistoryResponse,
)
from app.services.chat_service import ChatService, ChatServiceError
from app.config import settings

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    current_user: CurrentUser,
    db: DatabaseSession,
):
    """
    Send a message to the AI chat assistant.

    The assistant can:
    - Add new tasks
    - List tasks (all, pending, or completed)
    - Update task titles and descriptions
    - Mark tasks as complete/incomplete
    - Delete tasks

    Returns the assistant's response along with any tool calls made.
    """
    if not settings.OPENAI_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Chat service not configured. Please set OPENAI_API_KEY.",
        )

    chat_service = ChatService(db, current_user.id)

    try:
        response = await chat_service.process_message(
            message=request.message,
            conversation_id=request.conversation_id,
        )
        return ChatResponse(**response)
    except ChatServiceError as e:
        # Handle specific chat service errors with appropriate status codes
        if e.error_type == "rate_limit":
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=e.message,
            )
        elif e.error_type == "connection":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=e.message,
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=e.message,
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat processing error: {str(e)}",
        )


@router.post("/stream")
async def send_message_streamed(
    request: ChatRequest,
    current_user: CurrentUser,
    db: DatabaseSession,
):
    """
    Send a message to the AI chat assistant with streaming response.

    Returns a Server-Sent Events stream with the following event types:
    - conversation_id: The conversation ID
    - content: Chunks of the response text
    - tool_calls: Tool calls made by the assistant
    - error: Error message if something went wrong
    - done: Final event indicating completion
    """
    if not settings.OPENAI_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Chat service not configured. Please set OPENAI_API_KEY.",
        )

    chat_service = ChatService(db, current_user.id)

    return StreamingResponse(
        chat_service.process_message_streamed(
            message=request.message,
            conversation_id=request.conversation_id,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


@router.get("/history", response_model=ChatHistoryResponse)
async def get_history(
    current_user: CurrentUser,
    db: DatabaseSession,
    conversation_id: Optional[UUID] = None,
):
    """
    Get chat history for a conversation.

    If no conversation_id is provided, returns the most recent conversation.
    """
    chat_service = ChatService(db, current_user.id)
    history = await chat_service.get_history(conversation_id)
    return ChatHistoryResponse(**history)


@router.delete("/history", response_model=ClearHistoryResponse)
async def clear_history(
    current_user: CurrentUser,
    db: DatabaseSession,
    conversation_id: Optional[UUID] = None,
):
    """
    Clear chat history for a conversation.

    If conversation_id is provided, clears that specific conversation.
    """
    chat_service = ChatService(db, current_user.id)
    success = await chat_service.clear_history(conversation_id)

    if success:
        return ClearHistoryResponse(success=True, message="Conversation cleared")
    else:
        return ClearHistoryResponse(success=False, message="Conversation not found")
