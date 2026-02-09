# Phase 1: In-Memory Console Application - Requirements

## Functional Requirements

### FR-1: Add Task

#### FR-1.1: Task Creation
- User selects "Add Task" from main menu
- System prompts for task title (required)
- System prompts for task description (optional)
- System assigns unique auto-incrementing ID
- System records creation timestamp
- System displays confirmation with task ID

#### FR-1.2: Input Validation
- Title is required (cannot be empty)
- Title length: 1-200 characters
- Description is optional (can be empty)
- Description max length: 1000 characters
- Whitespace-only input is invalid

#### FR-1.3: Confirmation
- Display "Task #[ID] created successfully"
- Show task title in confirmation
- Return to main menu

---

### FR-2: View Task List

#### FR-2.1: Display All Tasks
- Show all tasks in memory
- Display in formatted, readable layout
- Include section header "=== Task List ==="

#### FR-2.2: Task Information Display
Each task displays:
- Task ID
- Title
- Description (or "No description" if empty)
- Status: `[ ]` incomplete, `[✓]` complete
- Creation time (formatted: YYYY-MM-DD HH:MM)

#### FR-2.3: Empty State
- If no tasks exist, display "No tasks found. Add a task to get started!"
- Return to main menu after display

#### FR-2.4: Formatting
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

Total: 2 tasks (1 complete, 1 incomplete)
```

---

### FR-3: Update Task

#### FR-3.1: Task Selection
- Display list of existing tasks with IDs
- Prompt user to enter task ID to update
- Validate task ID exists

#### FR-3.2: Update Options
- Prompt for new title (press Enter to keep current)
- Prompt for new description (press Enter to keep current)
- Apply same validation rules as creation

#### FR-3.3: Update Processing
- Preserve task ID, status, and creation time
- Update modified timestamp
- Display confirmation message

#### FR-3.4: Error Handling
- Invalid ID: "Task not found. Please try again."
- Return to main menu after update

---

### FR-4: Delete Task

#### FR-4.1: Task Selection
- Display list of existing tasks with IDs
- Prompt user to enter task ID to delete
- Validate task ID exists

#### FR-4.2: Confirmation
- Display task details before deletion
- Prompt "Are you sure you want to delete this task? (y/n)"
- Require explicit 'y' or 'Y' to proceed
- Any other input cancels deletion

#### FR-4.3: Deletion
- Remove task from memory
- Display "Task #[ID] deleted successfully"
- Return to main menu

#### FR-4.4: Error Handling
- Invalid ID: "Task not found. Please try again."
- Cancelled: "Deletion cancelled."

---

### FR-5: Mark Complete

#### FR-5.1: Task Selection
- Display list of existing tasks with IDs
- Prompt user to enter task ID
- Validate task ID exists

#### FR-5.2: Toggle Status
- If incomplete → mark as complete
- If complete → mark as incomplete (toggle)
- Update completion timestamp when marking complete
- Clear completion timestamp when marking incomplete

#### FR-5.3: Confirmation
- Complete: "Task #[ID] marked as complete!"
- Incomplete: "Task #[ID] marked as incomplete."
- Return to main menu

---

### FR-6: Main Menu

#### FR-6.1: Menu Display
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

#### FR-6.2: Menu Navigation
- Accept numeric input 1-6
- Invalid input shows error and re-displays menu
- Clear screen between operations (optional)

#### FR-6.3: Exit
- Option 6 exits application
- Display "Goodbye! Your tasks have been cleared."
- Exit cleanly with code 0

---

## Non-Functional Requirements

### NFR-1: Performance
- All operations complete instantly (in-memory)
- No noticeable delay for up to 1000 tasks

### NFR-2: Usability
- Clear, consistent prompts
- Informative error messages
- Consistent formatting throughout
- Easy to understand without documentation

### NFR-3: Reliability
- No crashes on invalid input
- Graceful handling of edge cases
- Data integrity during all operations

### NFR-4: Code Quality
- Clean, readable Python code
- Proper separation of concerns
- Type hints for function signatures
- Docstrings for modules and functions
- PEP 8 compliant formatting

### NFR-5: Maintainability
- Modular code structure
- Easy to extend for future phases
- Clear file organization
