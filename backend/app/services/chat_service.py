"""Chat service for AI-powered task management."""

import json
import logging
from datetime import datetime
from typing import AsyncGenerator, Optional
from uuid import UUID

from openai import OpenAI, RateLimitError, APIError, APIConnectionError
from sqlmodel import Session, select
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.config import settings
from app.models.conversation import Conversation
from app.models.message import Message
from app.mcp.tools import TOOL_DEFINITIONS, execute_tool

logger = logging.getLogger(__name__)


class ChatServiceError(Exception):
    """Custom exception for chat service errors with user-friendly messages."""

    def __init__(self, message: str, error_type: str = "general"):
        super().__init__(message)
        self.message = message
        self.error_type = error_type

SYSTEM_PROMPT = """You are a helpful task management assistant. You help users manage their todo list through natural conversation.

## Your Capabilities
You can:
- Add new tasks (with optional descriptions)
- List tasks (all, pending, or completed)
- Update task titles and descriptions
- Mark tasks as complete or incomplete
- Delete tasks

## Guidelines
1. Be concise but friendly
2. Always confirm when you've completed an action
3. If a request is unclear, ask for clarification
4. When listing tasks, format them clearly with IDs for reference
5. Confirm before deleting tasks if the user seems uncertain

## Response Style
- Keep responses short (1-3 sentences usually)
- Use the task title in confirmations
- Include task IDs when relevant for follow-up actions
- Format task lists clearly

## Examples
User: "Add a task to buy groceries"
You: "I've added 'buy groceries' to your tasks!"

User: "What's pending?"
You: "You have 3 pending tasks:
1. buy groceries (id: abc123)
2. call mom (id: def456)
3. finish report (id: ghi789)"

User: "Complete the first one"
You: "Done! 'buy groceries' has been marked as complete."
"""


class ChatService:
    """Service for handling AI chat interactions."""

    def __init__(self, db: Session, user_id: UUID):
        self.db = db
        self.user_id = user_id
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    async def process_message(
        self,
        message: str,
        conversation_id: Optional[UUID] = None
    ) -> dict:
        """
        Process a user message and return AI response.

        Args:
            message: User's message content
            conversation_id: Optional existing conversation ID

        Returns:
            dict with conversation_id, content, and tool_calls
        """
        # Get or create conversation
        conversation = await self._get_or_create_conversation(conversation_id)

        # Load conversation history
        history = await self._load_history(conversation.id)

        # Build messages for OpenAI
        messages = self._build_messages(history, message)

        # Save user message
        await self._save_message(conversation.id, "user", message)

        # Call OpenAI with tool support
        response_content, tool_calls_made = await self._call_openai_with_tools(messages)

        # Save assistant message
        await self._save_message(
            conversation.id,
            "assistant",
            response_content,
            tool_calls=tool_calls_made if tool_calls_made else None
        )

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        self.db.add(conversation)
        self.db.commit()

        return {
            "conversation_id": str(conversation.id),
            "content": response_content,
            "tool_calls": tool_calls_made
        }

    async def process_message_streamed(
        self,
        message: str,
        conversation_id: Optional[UUID] = None
    ) -> AsyncGenerator[str, None]:
        """
        Process a user message with streaming response.

        Yields:
            SSE-formatted chunks of the response
        """
        # Get or create conversation
        conversation = await self._get_or_create_conversation(conversation_id)

        # Load conversation history
        history = await self._load_history(conversation.id)

        # Build messages for OpenAI
        messages = self._build_messages(history, message)

        # Save user message
        await self._save_message(conversation.id, "user", message)

        # Yield conversation ID first
        yield f"data: {json.dumps({'type': 'conversation_id', 'data': str(conversation.id)})}\n\n"

        # Process with OpenAI (with tool loop)
        full_response = ""
        tool_calls_made = []

        try:
            response_content, tool_calls = await self._call_openai_with_tools_streamed(
                messages,
                lambda chunk: None  # We'll handle streaming differently
            )

            # For now, yield the full response (streaming within tool loop is complex)
            full_response = response_content
            tool_calls_made = tool_calls

            # Stream the response in chunks
            for i in range(0, len(full_response), 50):
                chunk = full_response[i:i+50]
                yield f"data: {json.dumps({'type': 'content', 'data': chunk})}\n\n"

            # Yield tool calls if any
            if tool_calls_made:
                yield f"data: {json.dumps({'type': 'tool_calls', 'data': tool_calls_made})}\n\n"

        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'data': str(e)})}\n\n"
            full_response = "I'm having trouble processing your request. Please try again."

        # Save assistant message
        await self._save_message(
            conversation.id,
            "assistant",
            full_response,
            tool_calls=tool_calls_made if tool_calls_made else None
        )

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        self.db.add(conversation)
        self.db.commit()

        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    async def get_history(self, conversation_id: Optional[UUID] = None) -> dict:
        """Get conversation history for the user."""
        if conversation_id:
            # Verify conversation belongs to user
            conversation = self.db.exec(
                select(Conversation).where(
                    Conversation.id == conversation_id,
                    Conversation.user_id == self.user_id
                )
            ).first()

            if not conversation:
                return {"conversation_id": None, "messages": []}
        else:
            # Get most recent conversation
            conversation = self.db.exec(
                select(Conversation)
                .where(Conversation.user_id == self.user_id)
                .order_by(Conversation.updated_at.desc())
            ).first()

            if not conversation:
                return {"conversation_id": None, "messages": []}

        # Get messages
        messages = self.db.exec(
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.created_at)
        ).all()

        return {
            "conversation_id": str(conversation.id),
            "messages": [
                {
                    "id": str(m.id),
                    "role": m.role,
                    "content": m.content,
                    "created_at": m.created_at.isoformat()
                }
                for m in messages
                if m.role in ("user", "assistant")  # Don't expose tool messages
            ]
        }

    async def clear_history(self, conversation_id: Optional[UUID] = None) -> bool:
        """Clear conversation history."""
        if conversation_id:
            conversation = self.db.exec(
                select(Conversation).where(
                    Conversation.id == conversation_id,
                    Conversation.user_id == self.user_id
                )
            ).first()

            if conversation:
                # Delete messages first (due to FK)
                messages = self.db.exec(
                    select(Message).where(Message.conversation_id == conversation.id)
                ).all()
                for m in messages:
                    self.db.delete(m)
                self.db.delete(conversation)
                self.db.commit()
                return True
        return False

    async def _get_or_create_conversation(
        self,
        conversation_id: Optional[UUID]
    ) -> Conversation:
        """Get existing conversation or create new one."""
        if conversation_id:
            conversation = self.db.exec(
                select(Conversation).where(
                    Conversation.id == conversation_id,
                    Conversation.user_id == self.user_id
                )
            ).first()

            if conversation:
                return conversation

        # Create new conversation
        conversation = Conversation(user_id=self.user_id)
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation

    async def _load_history(self, conversation_id: UUID) -> list[Message]:
        """Load recent conversation history."""
        messages = self.db.exec(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(settings.MAX_CONVERSATION_MESSAGES)
        ).all()

        return list(reversed(messages))

    def _build_messages(
        self,
        history: list[Message],
        new_message: str
    ) -> list[dict]:
        """Build OpenAI messages array from history."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        for msg in history:
            if msg.role == "user":
                messages.append({"role": "user", "content": msg.content})
            elif msg.role == "assistant":
                assistant_msg = {"role": "assistant", "content": msg.content or ""}
                if msg.tool_calls:
                    try:
                        assistant_msg["tool_calls"] = json.loads(msg.tool_calls)
                    except json.JSONDecodeError:
                        pass
                messages.append(assistant_msg)
            elif msg.role == "tool" and msg.tool_results:
                try:
                    results = json.loads(msg.tool_results)
                    for result in results:
                        messages.append({
                            "role": "tool",
                            "tool_call_id": result.get("tool_call_id", ""),
                            "content": json.dumps(result.get("output", {}))
                        })
                except json.JSONDecodeError:
                    pass

        # Add new user message
        messages.append({"role": "user", "content": new_message})

        return messages

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=30),
        retry=retry_if_exception_type((RateLimitError, APIConnectionError)),
        reraise=True
    )
    async def _call_openai_with_tools(
        self,
        messages: list[dict]
    ) -> tuple[str, list[dict]]:
        """
        Call OpenAI API with tool support.
        Handles the tool calling loop until we get a final response.
        Includes retry logic for rate limits and connection errors.
        """
        tool_calls_made = []
        current_messages = messages.copy()

        try:
            while True:
                response = self.client.chat.completions.create(
                    model=settings.OPENAI_MODEL,
                    messages=current_messages,
                    tools=TOOL_DEFINITIONS,
                    tool_choice="auto",
                    max_tokens=500,
                    temperature=0.7
                )

                assistant_message = response.choices[0].message

                # Check if we have tool calls
                if assistant_message.tool_calls:
                    # Add assistant message with tool calls
                    current_messages.append({
                        "role": "assistant",
                        "content": assistant_message.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments
                                }
                            }
                            for tc in assistant_message.tool_calls
                        ]
                    })

                    # Execute each tool call
                    for tool_call in assistant_message.tool_calls:
                        tool_name = tool_call.function.name
                        try:
                            arguments = json.loads(tool_call.function.arguments)
                        except json.JSONDecodeError:
                            arguments = {}

                        logger.info(f"Executing tool: {tool_name} with args: {arguments}")

                        # Execute tool
                        result = await execute_tool(
                            self.db,
                            self.user_id,
                            tool_name,
                            arguments
                        )

                        tool_calls_made.append({
                            "tool_call_id": tool_call.id,
                            "name": tool_name,
                            "arguments": arguments,
                            "result": result
                        })

                        # Add tool result to messages
                        current_messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(result)
                        })
                else:
                    # No tool calls - we have the final response
                    return assistant_message.content or "", tool_calls_made

        except RateLimitError as e:
            logger.warning(f"OpenAI rate limit exceeded: {e}")
            raise ChatServiceError(
                "The AI service is temporarily busy. Please wait a moment and try again.",
                error_type="rate_limit"
            )
        except APIConnectionError as e:
            logger.error(f"OpenAI connection error: {e}")
            raise ChatServiceError(
                "Unable to connect to the AI service. Please try again later.",
                error_type="connection"
            )
        except APIError as e:
            logger.error(f"OpenAI API error: {e}")
            raise ChatServiceError(
                "The AI service encountered an error. Please try again.",
                error_type="api_error"
            )

    async def _call_openai_with_tools_streamed(
        self,
        messages: list[dict],
        on_chunk: callable
    ) -> tuple[str, list[dict]]:
        """
        Call OpenAI with tools, returning full response.
        Streaming within the tool loop is complex, so we return the final result.
        """
        return await self._call_openai_with_tools(messages)

    async def _save_message(
        self,
        conversation_id: UUID,
        role: str,
        content: Optional[str],
        tool_calls: Optional[list[dict]] = None,
        tool_results: Optional[list[dict]] = None
    ) -> Message:
        """Save a message to the database."""
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            tool_calls=json.dumps(tool_calls) if tool_calls else None,
            tool_results=json.dumps(tool_results) if tool_results else None
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message
