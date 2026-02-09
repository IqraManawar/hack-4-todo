"""
User interface and menu handlers for the todo application.

This module provides all CLI interaction including menu display,
user input handling, validation, and operation handlers.
"""

from src.models import Task
from src.storage import storage


# ============================================================================
# Constants
# ============================================================================

TITLE_MAX_LENGTH = 200
DESCRIPTION_MAX_LENGTH = 1000

MENU = """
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
"""


# ============================================================================
# Input Helpers
# ============================================================================


def get_menu_choice() -> int:
    """
    Get and validate menu choice from user.

    Returns:
        Valid menu choice (1-6)
    """
    while True:
        try:
            choice = int(input("Enter your choice (1-6): "))
            if 1 <= choice <= 6:
                return choice
            print("Invalid choice. Please enter a number between 1 and 6.")
        except ValueError:
            print("Invalid input. Please enter a number.")


def get_title(prompt: str = "Enter task title (required): ") -> str:
    """
    Get and validate task title from user.

    Args:
        prompt: The prompt to display

    Returns:
        Valid title string
    """
    while True:
        title = input(prompt).strip()

        if not title:
            print("Error: Title cannot be empty. Please try again.")
            continue

        if len(title) > TITLE_MAX_LENGTH:
            print(f"Error: Title cannot exceed {TITLE_MAX_LENGTH} characters. Please try again.")
            continue

        return title


def get_description(prompt: str = "Enter task description (optional, press Enter to skip): ") -> str:
    """
    Get and validate task description from user.

    Args:
        prompt: The prompt to display

    Returns:
        Description string (may be empty)
    """
    while True:
        description = input(prompt)

        if len(description) > DESCRIPTION_MAX_LENGTH:
            print(f"Error: Description cannot exceed {DESCRIPTION_MAX_LENGTH} characters. Please try again.")
            continue

        return description


def get_task_id(prompt: str, allow_zero: bool = True) -> int:
    """
    Get and validate task ID from user.

    Args:
        prompt: The prompt to display
        allow_zero: Whether 0 is a valid input (for cancel)

    Returns:
        Valid task ID or 0 if cancelled
    """
    while True:
        try:
            task_id = int(input(prompt))
            if allow_zero and task_id == 0:
                return 0
            if task_id < 0:
                print("Please enter a valid task ID.")
                continue
            return task_id
        except ValueError:
            print("Invalid input. Please enter a number.")


def get_yes_no(prompt: str) -> bool:
    """
    Get yes/no confirmation from user.

    Args:
        prompt: The prompt to display

    Returns:
        True if user entered 'y' or 'Y', False otherwise
    """
    response = input(prompt).strip().lower()
    return response == 'y'


def pause() -> None:
    """Wait for user to press Enter before continuing."""
    input("\nPress Enter to continue...")


# ============================================================================
# Display Helpers
# ============================================================================


def display_menu() -> None:
    """Display the main menu."""
    print(MENU)


def display_task_summary(task: Task) -> None:
    """
    Display a one-line task summary.

    Args:
        task: The task to display
    """
    indicator, _ = task.format_status()
    print(f"  [{task.id}] {task.title} - {indicator}")


def display_task_full(task: Task) -> None:
    """
    Display full task details.

    Args:
        task: The task to display
    """
    indicator, status_text = task.format_status()
    description = task.description if task.description else "No description"

    print(f"\n[{task.id}] {task.title}")
    print(f"    Description: {description}")
    print(f"    Status: {indicator} {status_text}")
    print(f"    Created: {task.format_created_at()}")


def display_task_list() -> None:
    """Display all tasks in full format with summary."""
    tasks = storage.get_all()

    print("\n=== Task List ===")

    if not tasks:
        print("\nNo tasks found. Add a task to get started!")
        return

    for task in tasks:
        display_task_full(task)

    total = storage.count()
    complete = storage.count_complete()
    incomplete = storage.count_incomplete()

    print("\n─────────────────────────────────")
    print(f"Total: {total} tasks ({complete} complete, {incomplete} incomplete)")


def display_task_list_summary() -> None:
    """Display tasks as a summary list for selection."""
    tasks = storage.get_all()

    print("\nCurrent tasks:")
    for task in tasks:
        display_task_summary(task)
    print()


# ============================================================================
# Menu Handlers
# ============================================================================


def add_task_handler() -> None:
    """Handle the Add Task operation."""
    print("\n=== Add New Task ===\n")

    title = get_title()
    description = get_description()

    task = storage.add(title, description)

    print(f'\n✓ Task #{task.id} created successfully: "{task.title}"')
    pause()


def view_tasks_handler() -> None:
    """Handle the View Task List operation."""
    display_task_list()
    pause()


def update_task_handler() -> None:
    """Handle the Update Task operation."""
    print("\n=== Update Task ===")

    if storage.count() == 0:
        print("\nNo tasks found. Add a task first!")
        pause()
        return

    display_task_list_summary()

    task_id = get_task_id("Enter task ID to update (or 0 to cancel): ")

    if task_id == 0:
        print("\nUpdate cancelled.")
        pause()
        return

    task = storage.get(task_id)
    if task is None:
        print(f"\nError: Task #{task_id} not found. Please try again.")
        pause()
        return

    print(f'\nUpdating task #{task.id}: "{task.title}"')

    # Get new title
    print(f"\nCurrent title: {task.title}")
    new_title_input = input("Enter new title (press Enter to keep current): ").strip()

    if new_title_input:
        if len(new_title_input) > TITLE_MAX_LENGTH:
            print(f"Error: Title cannot exceed {TITLE_MAX_LENGTH} characters. Keeping current title.")
            new_title = None
        else:
            new_title = new_title_input
    else:
        print("(Keeping current title)")
        new_title = None

    # Get new description
    current_desc = task.description if task.description else "(empty)"
    print(f"\nCurrent description: {current_desc}")
    new_desc_input = input("Enter new description (press Enter to keep current): ")

    if new_desc_input:
        if len(new_desc_input) > DESCRIPTION_MAX_LENGTH:
            print(f"Error: Description cannot exceed {DESCRIPTION_MAX_LENGTH} characters. Keeping current description.")
            new_description = None
        else:
            new_description = new_desc_input
    else:
        print("(Keeping current description)")
        new_description = None

    # Apply updates
    storage.update(task_id, title=new_title, description=new_description)

    print(f"\n✓ Task #{task_id} updated successfully!")
    pause()


def delete_task_handler() -> None:
    """Handle the Delete Task operation."""
    print("\n=== Delete Task ===")

    if storage.count() == 0:
        print("\nNo tasks found. Nothing to delete!")
        pause()
        return

    display_task_list_summary()

    task_id = get_task_id("Enter task ID to delete (or 0 to cancel): ")

    if task_id == 0:
        print("\nDeletion cancelled.")
        pause()
        return

    task = storage.get(task_id)
    if task is None:
        print(f"\nError: Task #{task_id} not found. Please try again.")
        pause()
        return

    # Show task details and confirm
    indicator, status_text = task.format_status()
    print("\nYou are about to delete:")
    print(f"  [{task.id}] {task.title}")
    print(f"  Status: {indicator} {status_text}")
    print(f"  Created: {task.format_created_at()}")

    if get_yes_no("\nAre you sure you want to delete this task? (y/n): "):
        storage.delete(task_id)
        print(f"\n✓ Task #{task_id} deleted successfully!")
    else:
        print("\nDeletion cancelled.")

    pause()


def complete_task_handler() -> None:
    """Handle the Mark Complete/Incomplete operation."""
    print("\n=== Mark Complete/Incomplete ===")

    if storage.count() == 0:
        print("\nNo tasks found. Add a task first!")
        pause()
        return

    display_task_list_summary()

    task_id = get_task_id("Enter task ID to toggle (or 0 to cancel): ")

    if task_id == 0:
        print("\nOperation cancelled.")
        pause()
        return

    task = storage.toggle_complete(task_id)

    if task is None:
        print(f"\nError: Task #{task_id} not found. Please try again.")
    elif task.is_complete:
        print(f"\n✓ Task #{task_id} marked as complete!")
    else:
        print(f"\n✓ Task #{task_id} marked as incomplete.")

    pause()


# ============================================================================
# Main Application Loop
# ============================================================================


def run_app() -> None:
    """
    Main application loop.

    Displays the menu and routes to appropriate handlers
    until user chooses to exit.
    """
    handlers = {
        1: add_task_handler,
        2: view_tasks_handler,
        3: update_task_handler,
        4: delete_task_handler,
        5: complete_task_handler,
    }

    while True:
        display_menu()
        choice = get_menu_choice()

        if choice == 6:
            print("\nGoodbye! Your tasks have been cleared.")
            break

        handler = handlers.get(choice)
        if handler:
            handler()
