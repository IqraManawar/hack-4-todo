# Phase 1: In-Memory Console Application - Acceptance Criteria

## AC-1: Add Task

### AC-1.1: Basic Creation
- [ ] User can select "Add Task" from menu (option 1)
- [ ] System prompts for title
- [ ] System prompts for description
- [ ] Task is created with unique auto-incrementing ID
- [ ] Task is stored in memory
- [ ] Success message displays task ID and title
- [ ] User returns to main menu

### AC-1.2: Input Validation
- [ ] Empty title is rejected with error message
- [ ] Whitespace-only title is rejected
- [ ] Title over 200 characters is rejected
- [ ] Description over 1000 characters is rejected
- [ ] Empty description is allowed (optional field)
- [ ] User can retry after validation error

### AC-1.3: Data Integrity
- [ ] Created task has correct timestamp
- [ ] Task status defaults to incomplete
- [ ] Task ID is unique and sequential

---

## AC-2: View Task List

### AC-2.1: Display Tasks
- [ ] User can select "View Task List" from menu (option 2)
- [ ] All tasks display with ID, title, description
- [ ] Status indicator shows [ ] for incomplete
- [ ] Status indicator shows [✓] for complete
- [ ] Creation time displays in YYYY-MM-DD HH:MM format
- [ ] "No description" shows when description is empty

### AC-2.2: Summary
- [ ] Total task count is displayed
- [ ] Complete count is displayed
- [ ] Incomplete count is displayed

### AC-2.3: Empty State
- [ ] Empty list shows friendly message
- [ ] "No tasks found. Add a task to get started!"

---

## AC-3: Update Task

### AC-3.1: Task Selection
- [ ] User can select "Update Task" from menu (option 3)
- [ ] List of tasks with IDs is displayed
- [ ] User can enter task ID to update
- [ ] User can enter 0 to cancel
- [ ] Invalid ID shows error and reprompts

### AC-3.2: Update Process
- [ ] Current title is displayed
- [ ] User can enter new title or press Enter to keep
- [ ] Current description is displayed
- [ ] User can enter new description or press Enter to keep
- [ ] Validation rules apply to new values
- [ ] Success message confirms update

### AC-3.3: Data Integrity
- [ ] Task ID is preserved
- [ ] Creation time is preserved
- [ ] Completion status is preserved
- [ ] Updated timestamp is set

### AC-3.4: Edge Cases
- [ ] No tasks: shows "No tasks found. Add a task first!"
- [ ] Cancel: shows "Update cancelled."

---

## AC-4: Delete Task

### AC-4.1: Task Selection
- [ ] User can select "Delete Task" from menu (option 4)
- [ ] List of tasks with IDs is displayed
- [ ] User can enter task ID to delete
- [ ] User can enter 0 to cancel
- [ ] Invalid ID shows error and reprompts

### AC-4.2: Confirmation
- [ ] Task details are displayed before deletion
- [ ] User must confirm with y/Y to proceed
- [ ] Any other input cancels deletion
- [ ] Cancelled deletion shows "Deletion cancelled."

### AC-4.3: Deletion
- [ ] Confirmed deletion removes task from memory
- [ ] Success message shows task ID
- [ ] Task no longer appears in list

### AC-4.4: Edge Cases
- [ ] No tasks: shows "No tasks found. Nothing to delete!"

---

## AC-5: Mark Complete/Incomplete

### AC-5.1: Task Selection
- [ ] User can select option 5 from menu
- [ ] List of tasks with current status is displayed
- [ ] User can enter task ID to toggle
- [ ] User can enter 0 to cancel
- [ ] Invalid ID shows error and reprompts

### AC-5.2: Toggle Behavior
- [ ] Incomplete task becomes complete
- [ ] Complete task becomes incomplete
- [ ] Appropriate message for each direction
- [ ] "marked as complete!" for incomplete → complete
- [ ] "marked as incomplete." for complete → incomplete

### AC-5.3: Data Integrity
- [ ] Completion timestamp set when marking complete
- [ ] Completion timestamp cleared when marking incomplete
- [ ] Other task attributes preserved

### AC-5.4: Edge Cases
- [ ] No tasks: shows "No tasks found. Add a task first!"
- [ ] Cancel: shows "Operation cancelled."

---

## AC-6: Main Menu

### AC-6.1: Display
- [ ] Menu displays with box-drawing characters
- [ ] All 6 options clearly visible
- [ ] Prompt asks for choice (1-6)

### AC-6.2: Navigation
- [ ] Option 1 goes to Add Task
- [ ] Option 2 goes to View Task List
- [ ] Option 3 goes to Update Task
- [ ] Option 4 goes to Delete Task
- [ ] Option 5 goes to Mark Complete/Incomplete
- [ ] Option 6 exits application

### AC-6.3: Invalid Input
- [ ] Non-numeric input shows error
- [ ] Out-of-range number shows error
- [ ] Menu redisplays after error

---

## AC-7: Exit

### AC-7.1: Clean Exit
- [ ] User can select option 6 to exit
- [ ] Goodbye message is displayed
- [ ] Application exits with code 0
- [ ] No errors or exceptions on exit

---

## AC-8: User Experience

### AC-8.1: Prompts
- [ ] All prompts are clear and consistent
- [ ] "Press Enter to continue..." after each operation
- [ ] Error messages are helpful

### AC-8.2: Formatting
- [ ] Consistent use of section headers (===)
- [ ] Consistent spacing between elements
- [ ] Box-drawing characters display correctly

### AC-8.3: Error Handling
- [ ] Application never crashes on invalid input
- [ ] All edge cases handled gracefully
- [ ] Users can always return to main menu

---

## AC-9: Code Quality

### AC-9.1: Structure
- [ ] Code organized in separate modules (main, models, storage, ui)
- [ ] Entry point is `src/main.py`
- [ ] Package structure with `__init__.py`

### AC-9.2: Python Standards
- [ ] Type hints on function signatures
- [ ] Docstrings on modules and functions
- [ ] PEP 8 compliant formatting
- [ ] No unused imports or variables

### AC-9.3: Maintainability
- [ ] Clear separation of concerns
- [ ] Functions have single responsibility
- [ ] Code is readable without comments

---

## Test Scenarios

### Scenario 1: New User Flow
```
1. Start application → Menu displays
2. Select "View Task List" → "No tasks found" message
3. Select "Add Task" → Enter "Buy groceries" → Enter "Milk, eggs"
4. See "Task #1 created successfully"
5. Select "View Task List" → See task with ID 1
6. Select "Exit" → Application closes
```

### Scenario 2: Complete Workflow
```
1. Add task "Task A"
2. Add task "Task B"
3. View list → 2 tasks, both incomplete
4. Mark task 1 complete
5. View list → 1 complete, 1 incomplete
6. Update task 2 title to "Task B Updated"
7. View list → Shows updated title
8. Delete task 1 → Confirm with 'y'
9. View list → Only task 2 remains
```

### Scenario 3: Error Recovery
```
1. Select "Update Task" with no tasks → Shows error message
2. Select "Add Task" → Enter empty title → Error, reprompt
3. Enter valid title → Success
4. Select "Delete Task" → Enter invalid ID → Error, reprompt
5. Enter 0 → Cancellation message
6. Exit → Clean shutdown
```

---

## Definition of Done

Phase 1 is complete when:

1. All acceptance criteria above are checked
2. Application runs with `uv run python src/main.py`
3. All 5 CRUD features work correctly
4. No crashes or unhandled exceptions
5. Code follows Python best practices
6. Project structure matches specification
7. README.md has complete setup instructions
8. CLAUDE.md has Claude Code instructions
9. Demonstration video recorded (≤90 seconds)
