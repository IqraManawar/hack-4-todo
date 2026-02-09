"""
Task data model for the todo application.

This module defines the Task dataclass that represents a todo item
with all its attributes and metadata.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Task:
    """
    Represents a todo task in the application.

    Attributes:
        id: Unique identifier for the task (auto-assigned by storage)
        title: Task title (required, 1-200 characters)
        description: Task description (optional, max 1000 characters)
        is_complete: Whether the task is completed
        created_at: Timestamp when task was created
        updated_at: Timestamp of last modification (None if never updated)
        completed_at: Timestamp when task was completed (None if incomplete)
    """

    id: int
    title: str
    description: str = ""
    is_complete: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def format_created_at(self) -> str:
        """Format creation timestamp for display."""
        return self.created_at.strftime("%Y-%m-%d %H:%M")

    def format_status(self) -> tuple[str, str]:
        """
        Return status indicator and text.

        Returns:
            Tuple of (indicator, text) for display
        """
        if self.is_complete:
            return "[✓]", "Complete"
        return "[ ]", "Incomplete"
