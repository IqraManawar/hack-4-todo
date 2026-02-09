"""CloudEvents schema definitions for Todo App events."""

from datetime import datetime
from typing import Any, Literal, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class CloudEvent(BaseModel):
    """CloudEvents 1.0 specification compliant event schema."""

    specversion: str = "1.0"
    type: str
    source: str
    id: str = Field(default_factory=lambda: str(uuid4()))
    time: datetime = Field(default_factory=datetime.utcnow)
    datacontenttype: str = "application/json"
    subject: Optional[str] = None
    data: dict[str, Any]

    def to_nats_subject(self) -> str:
        """Convert event type to NATS subject format."""
        # Convert com.todoapp.todo.created -> todo.created
        parts = self.type.split(".")
        if len(parts) >= 3:
            return ".".join(parts[-2:])
        return self.type


class TodoEventData(BaseModel):
    """Base data for todo events."""

    todo_id: UUID
    user_id: UUID
    title: str
    description: Optional[str] = None
    is_completed: bool = False
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class TodoCreatedEvent(CloudEvent):
    """Event emitted when a new todo is created."""

    type: Literal["com.todoapp.todo.created"] = "com.todoapp.todo.created"
    source: str = "/api/tasks"


class TodoUpdatedEvent(CloudEvent):
    """Event emitted when a todo is updated."""

    type: Literal["com.todoapp.todo.updated"] = "com.todoapp.todo.updated"
    source: str = "/api/tasks"


class TodoCompletedEvent(CloudEvent):
    """Event emitted when a todo is marked as completed."""

    type: Literal["com.todoapp.todo.completed"] = "com.todoapp.todo.completed"
    source: str = "/api/tasks"


class TodoDeletedEvent(CloudEvent):
    """Event emitted when a todo is deleted."""

    type: Literal["com.todoapp.todo.deleted"] = "com.todoapp.todo.deleted"
    source: str = "/api/tasks"


class TodoOverdueEvent(CloudEvent):
    """Event emitted when a todo becomes overdue."""

    type: Literal["com.todoapp.todo.overdue"] = "com.todoapp.todo.overdue"
    source: str = "/scheduler/overdue-check"


class UserEventData(BaseModel):
    """Base data for user events."""

    user_id: UUID
    email: str
    created_at: datetime


class UserRegisteredEvent(CloudEvent):
    """Event emitted when a new user registers."""

    type: Literal["com.todoapp.user.registered"] = "com.todoapp.user.registered"
    source: str = "/api/auth"
