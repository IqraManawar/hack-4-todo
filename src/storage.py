"""
In-memory task storage for the todo application.

This module provides the TaskStorage class that manages all task
data in memory using a dictionary-based storage system.
"""

from datetime import datetime
from typing import Optional

from src.models import Task


class TaskStorage:
    """
    Manages in-memory task storage.

    Uses a dictionary to store tasks with their IDs as keys.
    Provides CRUD operations and helper methods for task management.

    Attributes:
        _tasks: Dictionary mapping task IDs to Task objects
        _next_id: Counter for generating unique IDs
    """

    def __init__(self) -> None:
        """Initialize empty storage with ID counter starting at 1."""
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def add(self, title: str, description: str = "") -> Task:
        """
        Add a new task to storage.

        Args:
            title: The task title (should be pre-validated)
            description: Optional task description

        Returns:
            The newly created Task object with assigned ID
        """
        task = Task(
            id=self._next_id,
            title=title.strip(),
            description=description.strip(),
        )
        self._tasks[self._next_id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Optional[Task]:
        """
        Get a task by its ID.

        Args:
            task_id: The ID of the task to retrieve

        Returns:
            The Task object if found, None otherwise
        """
        return self._tasks.get(task_id)

    def get_all(self) -> list[Task]:
        """
        Get all tasks sorted by ID.

        Returns:
            List of all Task objects sorted by ID ascending
        """
        return sorted(self._tasks.values(), key=lambda t: t.id)

    def update(
        self,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
    ) -> bool:
        """
        Update a task's title and/or description.

        Args:
            task_id: The ID of the task to update
            title: New title (None to keep current)
            description: New description (None to keep current)

        Returns:
            True if task was updated, False if task not found
        """
        task = self._tasks.get(task_id)
        if task is None:
            return False

        if title is not None:
            task.title = title.strip()
        if description is not None:
            task.description = description.strip()

        task.updated_at = datetime.now()
        return True

    def delete(self, task_id: int) -> bool:
        """
        Delete a task from storage.

        Args:
            task_id: The ID of the task to delete

        Returns:
            True if task was deleted, False if task not found
        """
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def toggle_complete(self, task_id: int) -> Optional[Task]:
        """
        Toggle a task's completion status.

        If incomplete, marks as complete and sets completed_at timestamp.
        If complete, marks as incomplete and clears completed_at.

        Args:
            task_id: The ID of the task to toggle

        Returns:
            The updated Task object if found, None otherwise
        """
        task = self._tasks.get(task_id)
        if task is None:
            return None

        task.is_complete = not task.is_complete

        if task.is_complete:
            task.completed_at = datetime.now()
        else:
            task.completed_at = None

        return task

    def count(self) -> int:
        """Return the total number of tasks."""
        return len(self._tasks)

    def count_complete(self) -> int:
        """Return the number of completed tasks."""
        return sum(1 for task in self._tasks.values() if task.is_complete)

    def count_incomplete(self) -> int:
        """Return the number of incomplete tasks."""
        return sum(1 for task in self._tasks.values() if not task.is_complete)


# Global storage instance
storage = TaskStorage()
