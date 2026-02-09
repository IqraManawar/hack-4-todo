# Phase 1: In-Memory Console Application - Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Interface Layer                        │
│                         (ui.py)                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    Main Menu Loop                          │  │
│  │  display_menu() → get_choice() → route_to_handler()       │  │
│  └───────────────────────────────────────────────────────────┘  │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │add_task │ │view_list│ │update   │ │delete   │ │complete │   │
│  │_handler │ │_handler │ │_handler │ │_handler │ │_handler │   │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘   │
└───────┼──────────┼──────────┼──────────┼──────────┼─────────────┘
        │          │          │          │          │
        ▼          ▼          ▼          ▼          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Storage Layer                               │
│                       (storage.py)                               │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                   TaskStorage Class                        │  │
│  │  - tasks: Dict[int, Task]     # In-memory storage         │  │
│  │  - next_id: int               # Auto-increment counter    │  │
│  │                                                            │  │
│  │  Methods:                                                  │  │
│  │  - add(task) → int            # Returns new ID            │  │
│  │  - get(id) → Task | None      # Get by ID                 │  │
│  │  - get_all() → List[Task]     # Get all tasks             │  │
│  │  - update(id, task) → bool    # Update existing           │  │
│  │  - delete(id) → bool          # Remove task               │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Model Layer                                 │
│                       (models.py)                                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    Task Dataclass                          │  │
│  │  - id: int                                                 │  │
│  │  - title: str                                              │  │
│  │  - description: str                                        │  │
│  │  - is_complete: bool                                       │  │
│  │  - created_at: datetime                                    │  │
│  │  - updated_at: datetime | None                             │  │
│  │  - completed_at: datetime | None                           │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
/
├── specs/
│   └── phase-1-console/
│       ├── overview.md
│       ├── requirements.md
│       ├── architecture.md          # This file
│       ├── data-models.md
│       ├── cli-interface.md
│       └── acceptance.md
├── src/
│   ├── __init__.py                  # Package marker
│   ├── main.py                      # Entry point
│   ├── models.py                    # Task dataclass
│   ├── storage.py                   # In-memory storage
│   └── ui.py                        # Menu and handlers
├── pyproject.toml                   # UV/Python config
├── README.md                        # Setup instructions
├── CLAUDE.md                        # Claude Code instructions
└── CONSTITUTION.md                  # Project principles
```

## Module Responsibilities

### main.py
- Entry point for the application
- Initialize storage instance
- Start main menu loop
- Handle application exit

```python
"""Todo Application - Entry Point"""
from ui import run_app

def main():
    """Start the todo application."""
    run_app()

if __name__ == "__main__":
    main()
```

### models.py
- Define Task dataclass
- Immutable data structure
- Type hints for all fields

```python
"""Task data model."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class Task:
    """Represents a todo task."""
    id: int
    title: str
    description: str
    is_complete: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
```

### storage.py
- Singleton pattern for storage
- Dictionary-based task storage
- CRUD operations

```python
"""In-memory task storage."""
from typing import Dict, List, Optional
from models import Task

class TaskStorage:
    """Manages in-memory task storage."""

    def __init__(self):
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1

    def add(self, title: str, description: str) -> Task:
        """Add a new task and return it."""
        pass

    def get(self, task_id: int) -> Optional[Task]:
        """Get a task by ID."""
        pass

    def get_all(self) -> List[Task]:
        """Get all tasks."""
        pass

    def update(self, task_id: int, title: str = None, description: str = None) -> bool:
        """Update a task. Returns True if successful."""
        pass

    def delete(self, task_id: int) -> bool:
        """Delete a task. Returns True if successful."""
        pass

    def toggle_complete(self, task_id: int) -> Optional[Task]:
        """Toggle task completion status. Returns updated task or None."""
        pass

# Global storage instance
storage = TaskStorage()
```

### ui.py
- Display functions (menu, task list, prompts)
- Input handling and validation
- Menu routing logic
- User feedback messages

```python
"""User interface and menu handlers."""
from storage import storage
from models import Task

def display_menu() -> None:
    """Display the main menu."""
    pass

def get_valid_choice() -> int:
    """Get and validate menu choice."""
    pass

def add_task_handler() -> None:
    """Handle add task operation."""
    pass

def view_tasks_handler() -> None:
    """Handle view task list operation."""
    pass

def update_task_handler() -> None:
    """Handle update task operation."""
    pass

def delete_task_handler() -> None:
    """Handle delete task operation."""
    pass

def complete_task_handler() -> None:
    """Handle mark complete operation."""
    pass

def run_app() -> None:
    """Main application loop."""
    pass
```

## Data Flow

### Add Task Flow
```
User Input → validate_title() → validate_description() → storage.add() → display_confirmation()
```

### View Tasks Flow
```
storage.get_all() → format_tasks() → display_task_list()
```

### Update Task Flow
```
display_task_list() → get_task_id() → storage.get() →
get_new_values() → validate_input() → storage.update() → display_confirmation()
```

### Delete Task Flow
```
display_task_list() → get_task_id() → storage.get() →
confirm_deletion() → storage.delete() → display_confirmation()
```

### Mark Complete Flow
```
display_task_list() → get_task_id() → storage.toggle_complete() → display_confirmation()
```

## Error Handling Strategy

| Error Type | Handling |
|------------|----------|
| Invalid menu choice | Display error, re-show menu |
| Empty title | Display error, re-prompt |
| Title too long | Display error, re-prompt |
| Task not found | Display error, return to menu |
| Invalid task ID | Display error, re-prompt |

## Design Decisions

1. **In-Memory Storage**: Simple dict-based storage for Phase 1 simplicity
2. **Global Storage Instance**: Single storage instance shared across modules
3. **Dataclass for Task**: Immutable, typed data structure
4. **Separation of Concerns**: Models, storage, and UI in separate modules
5. **No External Dependencies**: Pure Python for Phase 1 (optional Rich for formatting)
