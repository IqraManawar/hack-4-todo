# Phase 1: In-Memory Console Application - CLI Interface

## Main Menu

### Display Format

```
╔════════════════════════════════╗
║       TODO APPLICATION         ║
╠════════════════════════════════╣
║  1. Add Task                   ║
║  2. View Task List             ║
║  3. Update Task                ║
║  4. Delete Task                ║
║  5. Mark Complete/Incomplete   ║
║  6. Exit                       ║
╚════════════════════════════════╝
Enter your choice (1-6):
```

### Menu Behavior

| Input | Action |
|-------|--------|
| 1 | Go to Add Task flow |
| 2 | Go to View Task List |
| 3 | Go to Update Task flow |
| 4 | Go to Delete Task flow |
| 5 | Go to Mark Complete flow |
| 6 | Exit application |
| Other | Show error, redisplay menu |

### Invalid Input Response

```
Invalid choice. Please enter a number between 1 and 6.
```

---

## 1. Add Task Flow

### Prompts

```
=== Add New Task ===

Enter task title (required): Buy groceries
Enter task description (optional, press Enter to skip): Milk, eggs, bread

✓ Task #1 created successfully: "Buy groceries"

Press Enter to continue...
```

### Validation Errors

```
# Empty title
Enter task title (required):
Error: Title cannot be empty. Please try again.
Enter task title (required):

# Title too long (>200 chars)
Enter task title (required): [very long text...]
Error: Title cannot exceed 200 characters. Please try again.
Enter task title (required):

# Description too long (>1000 chars)
Enter task description (optional, press Enter to skip): [very long text...]
Error: Description cannot exceed 1000 characters. Please try again.
Enter task description (optional, press Enter to skip):
```

---

## 2. View Task List Flow

### With Tasks

```
=== Task List ===

[1] Buy groceries
    Description: Milk, eggs, bread
    Status: [ ] Incomplete
    Created: 2024-01-15 10:30

[2] Call dentist
    Description: No description
    Status: [✓] Complete
    Created: 2024-01-15 11:45

[3] Finish report
    Description: Include Q4 data
    Status: [ ] Incomplete
    Created: 2024-01-15 14:00

─────────────────────────────────
Total: 3 tasks (1 complete, 2 incomplete)

Press Enter to continue...
```

### Empty State

```
=== Task List ===

No tasks found. Add a task to get started!

Press Enter to continue...
```

---

## 3. Update Task Flow

### Task Selection

```
=== Update Task ===

Current tasks:
  [1] Buy groceries - [ ] Incomplete
  [2] Call dentist - [✓] Complete
  [3] Finish report - [ ] Incomplete

Enter task ID to update (or 0 to cancel): 1
```

### Update Prompts

```
Updating task #1: "Buy groceries"

Current title: Buy groceries
Enter new title (press Enter to keep current): Get groceries

Current description: Milk, eggs, bread
Enter new description (press Enter to keep current): Milk, eggs, bread, butter

✓ Task #1 updated successfully!

Press Enter to continue...
```

### Keep Current Values

```
Current title: Buy groceries
Enter new title (press Enter to keep current):
(Keeping current title)

Current description: Milk, eggs, bread
Enter new description (press Enter to keep current):
(Keeping current description)

✓ Task #1 updated successfully!
```

### Error Cases

```
# No tasks exist
=== Update Task ===

No tasks found. Add a task first!

Press Enter to continue...

# Invalid task ID
Enter task ID to update (or 0 to cancel): 99
Error: Task #99 not found. Please try again.
Enter task ID to update (or 0 to cancel):

# Cancel operation
Enter task ID to update (or 0 to cancel): 0
Update cancelled.

Press Enter to continue...
```

---

## 4. Delete Task Flow

### Task Selection

```
=== Delete Task ===

Current tasks:
  [1] Buy groceries - [ ] Incomplete
  [2] Call dentist - [✓] Complete
  [3] Finish report - [ ] Incomplete

Enter task ID to delete (or 0 to cancel): 2
```

### Confirmation

```
You are about to delete:
  [2] Call dentist
  Status: [✓] Complete
  Created: 2024-01-15 11:45

Are you sure you want to delete this task? (y/n): y

✓ Task #2 deleted successfully!

Press Enter to continue...
```

### Cancel Deletion

```
Are you sure you want to delete this task? (y/n): n

Deletion cancelled.

Press Enter to continue...
```

### Error Cases

```
# No tasks exist
=== Delete Task ===

No tasks found. Nothing to delete!

Press Enter to continue...

# Invalid task ID
Enter task ID to delete (or 0 to cancel): 99
Error: Task #99 not found. Please try again.
Enter task ID to delete (or 0 to cancel):

# Cancel operation
Enter task ID to delete (or 0 to cancel): 0
Deletion cancelled.

Press Enter to continue...
```

---

## 5. Mark Complete/Incomplete Flow

### Task Selection

```
=== Mark Complete/Incomplete ===

Current tasks:
  [1] Buy groceries - [ ] Incomplete
  [2] Call dentist - [✓] Complete
  [3] Finish report - [ ] Incomplete

Enter task ID to toggle (or 0 to cancel): 1
```

### Toggle Results

```
# Marking incomplete task as complete
✓ Task #1 marked as complete!

Press Enter to continue...

# Marking complete task as incomplete
✓ Task #2 marked as incomplete.

Press Enter to continue...
```

### Error Cases

```
# No tasks exist
=== Mark Complete/Incomplete ===

No tasks found. Add a task first!

Press Enter to continue...

# Invalid task ID
Enter task ID to toggle (or 0 to cancel): 99
Error: Task #99 not found. Please try again.
Enter task ID to toggle (or 0 to cancel):

# Cancel operation
Enter task ID to toggle (or 0 to cancel): 0
Operation cancelled.

Press Enter to continue...
```

---

## 6. Exit Flow

```
Goodbye! Your tasks have been cleared.
```

Application exits with code 0.

---

## Input Handling

### Numeric Input

```python
def get_int_input(prompt: str, min_val: int, max_val: int) -> int:
    """Get validated integer input within range."""
    while True:
        try:
            value = int(input(prompt))
            if min_val <= value <= max_val:
                return value
            print(f"Please enter a number between {min_val} and {max_val}.")
        except ValueError:
            print("Invalid input. Please enter a number.")
```

### Yes/No Confirmation

```python
def get_yes_no(prompt: str) -> bool:
    """Get yes/no confirmation from user."""
    response = input(prompt).strip().lower()
    return response == 'y'
```

### Text Input with Validation

```python
def get_text_input(prompt: str, required: bool = False, max_length: int = None) -> str:
    """Get validated text input."""
    while True:
        value = input(prompt).strip()

        if required and not value:
            print("This field is required. Please try again.")
            continue

        if max_length and len(value) > max_length:
            print(f"Input cannot exceed {max_length} characters. Please try again.")
            continue

        return value
```

---

## Visual Constants

### Symbols

| Symbol | Usage |
|--------|-------|
| ✓ | Success messages, complete status |
| [ ] | Incomplete task indicator |
| [✓] | Complete task indicator |
| === | Section headers |
| ─── | Separators |

### Box Drawing Characters

```
╔ ═ ╗   Top corners and horizontal
║   ║   Vertical sides
╠ ═ ╣   Middle separators
╚ ═ ╝   Bottom corners
```

---

## Screen Flow Diagram

```
                    ┌─────────────┐
                    │  Main Menu  │
                    └──────┬──────┘
                           │
        ┌──────┬──────┬────┴────┬──────┬──────┐
        │      │      │         │      │      │
        ▼      ▼      ▼         ▼      ▼      ▼
     ┌─────┐┌─────┐┌──────┐┌──────┐┌──────┐┌─────┐
     │ Add ││View ││Update││Delete││Toggle││Exit │
     │Task ││List ││ Task ││ Task ││Status││     │
     └──┬──┘└──┬──┘└──┬───┘└──┬───┘└──┬───┘└─────┘
        │      │      │       │       │
        └──────┴──────┴───────┴───────┘
                      │
                      ▼
               ┌─────────────┐
               │  Main Menu  │
               └─────────────┘
```

Each operation returns to the main menu after completion.
