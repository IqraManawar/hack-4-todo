"""Event-driven architecture module for Todo App."""

from .publisher import EventPublisher, get_event_publisher
from .schemas import (
    CloudEvent,
    TodoCreatedEvent,
    TodoUpdatedEvent,
    TodoCompletedEvent,
    TodoDeletedEvent,
    UserRegisteredEvent,
)

__all__ = [
    "EventPublisher",
    "get_event_publisher",
    "CloudEvent",
    "TodoCreatedEvent",
    "TodoUpdatedEvent",
    "TodoCompletedEvent",
    "TodoDeletedEvent",
    "UserRegisteredEvent",
]
