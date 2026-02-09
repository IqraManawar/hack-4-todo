# Phase 1: In-Memory Console Application - Data Models

## Task Model

### Python Dataclass Definition

```python
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class Task:
    """
    Represents a todo task in the application.

    Attributes:
        id: Unique identifier for the task (auto-assigned)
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
```

### Field Specifications

| Field | Type | Required | Constraints | Default |
|-------|------|----------|-------------|---------|
| id | int | Yes | Positive integer, unique | Auto-assigned |
| title | str | Yes | 1-200 characters, non-empty | - |
| description | str | No | 0-1000 characters | "" |
| is_complete | bool | No | - | False |
| created_at | datetime | Yes | - | Current time |
| updated_at | datetime | No | - | None |
| completed_at | datetime | No | - | None |

## Storage Model

### TaskStorage Class

```python
from typing import Dict, List, Optional
from models import Task

class TaskStorage:
    """
    In-memory storage for tasks using a dictionary.

    Attributes:
        _tasks: Dictionary mapping task IDs to Task objects
        _next_id: Counter for generating unique IDs
    """

    def __init__(self):
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1
```

### Storage Operations

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| add | title: str, description: str | Task | Create and store new task |
| get | task_id: int | Task or None | Retrieve task by ID |
| get_all | - | List[Task] | Get all tasks sorted by ID |
| update | task_id: int, title: str, description: str | bool | Update task, return success |
| delete | task_id: int | bool | Remove task, return success |
| toggle_complete | task_id: int | Task or None | Toggle status, return task |
| count | - | int | Return total task count |
| count_complete | - | int | Return completed task count |

## Validation Rules

### Title Validation

```python
def validate_title(title: str) -> tuple[bool, str]:
    """
    Validate task title.

    Returns:
        (True, "") if valid
        (False, error_message) if invalid
    """
    if not title or not title.strip():
        return False, "Title cannot be empty."

    title = title.strip()

    if len(title) > 200:
        return False, "Title cannot exceed 200 characters."

    return True, ""
```

### Description Validation

```python
def validate_description(description: str) -> tuple[bool, str]:
    """
    Validate task description.

    Returns:
        (True, "") if valid
        (False, error_message) if invalid
    """
    if len(description) > 1000:
        return False, "Description cannot exceed 1000 characters."

    return True, ""
```

## Example Data

### Sample Tasks

```python
# Task 1: Complete with description
Task(
    id=1,
    title="Buy groceries",
    description="Milk, eggs, bread, butter",
    is_complete=True,
    created_at=datetime(2024, 1, 15, 10, 30),
    updated_at=None,
    completed_at=datetime(2024, 1, 15, 14, 45)
)

# Task 2: Incomplete without description
Task(
    id=2,
    title="Call dentist",
    description="",
    is_complete=False,
    created_at=datetime(2024, 1, 15, 11, 0),
    updated_at=None,
    completed_at=None
)

# Task 3: Updated task
Task(
    id=3,
    title="Finish project report",
    description="Include Q4 financial data",
    is_complete=False,
    created_at=datetime(2024, 1, 14, 9, 0),
    updated_at=datetime(2024, 1, 15, 16, 30),
    completed_at=None
)
```

## Display Formatting

### Task Display Format

```
[{id}] {title}
    Description: {description or "No description"}
    Status: {status_indicator} {status_text}
    Created: {created_at formatted}
```

### Status Indicators

| Status | Indicator | Text |
|--------|-----------|------|
| Incomplete | [ ] | Incomplete |
| Complete | [✓] | Complete |

### Date Format

- Format: `YYYY-MM-DD HH:MM`
- Example: `2024-01-15 10:30`

```python
def format_datetime(dt: datetime) -> str:
    """Format datetime for display."""
    return dt.strftime("%Y-%m-%d %H:%M")
```

## State Transitions

### Task Lifecycle

```
                    ┌─────────────┐
                    │   Created   │
                    │ (incomplete)│
                    └──────┬──────┘
                           │
           ┌───────────────┼───────────────┐
           │               │               │
           ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │  Updated   │  │ Completed  │  │  Deleted   │
    │            │  │            │  │            │
    └────────────┘  └──────┬─────┘  └────────────┘
                           │
                           ▼
                    ┌────────────┐
                    │Uncompleted │
                    │ (toggle)   │
                    └────────────┘
```

### State Changes

| Action | Fields Modified |
|--------|-----------------|
| Create | id, title, description, created_at |
| Update | title/description, updated_at |
| Complete | is_complete=True, completed_at |
| Uncomplete | is_complete=False, completed_at=None |
| Delete | (removed from storage) |
