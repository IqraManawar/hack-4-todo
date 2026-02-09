"""MCP Tool definitions and execution for task management."""

import json
import logging
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from sqlmodel import Session, select

from app.models.task import Task

logger = logging.getLogger(__name__)

# OpenAI Function Definitions (MCP-style tools)
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Create a new task for the user. Use this when the user wants to add, create, or remember something.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title/name of the task (required, max 200 chars)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional detailed description of the task"
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List the user's tasks. Can filter by status: all, pending (incomplete), or completed.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["all", "pending", "completed"],
                        "description": "Filter tasks by status (default: all)"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update a task's title or description. Requires the task ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The ID of the task to update"
                    },
                    "title": {
                        "type": "string",
                        "description": "New title for the task"
                    },
                    "description": {
                        "type": "string",
                        "description": "New description for the task"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Permanently delete a task. Use with caution.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The ID of the task to delete"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as complete or incomplete (toggle completion status).",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The ID of the task to mark complete/incomplete"
                    },
                    "is_completed": {
                        "type": "boolean",
                        "description": "Set to true to mark complete, false to mark incomplete (default: true)"
                    }
                },
                "required": ["task_id"]
            }
        }
    }
]


async def execute_tool(
    db: Session,
    user_id: UUID,
    tool_name: str,
    arguments: dict[str, Any]
) -> dict[str, Any]:
    """
    Execute an MCP tool with the given arguments.
    User ID is injected from JWT - never from AI.
    """
    logger.info(f"Executing tool: {tool_name} for user: {user_id}")

    try:
        if tool_name == "add_task":
            return await _add_task(db, user_id, arguments)
        elif tool_name == "list_tasks":
            return await _list_tasks(db, user_id, arguments)
        elif tool_name == "update_task":
            return await _update_task(db, user_id, arguments)
        elif tool_name == "delete_task":
            return await _delete_task(db, user_id, arguments)
        elif tool_name == "complete_task":
            return await _complete_task(db, user_id, arguments)
        else:
            return {"success": False, "error": f"Unknown tool: {tool_name}"}
    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        return {"success": False, "error": str(e)}


async def _add_task(db: Session, user_id: UUID, args: dict) -> dict:
    """Create a new task for the user."""
    title = args.get("title", "").strip()
    description = args.get("description")

    # Validation
    if not title:
        return {"success": False, "error": "Title cannot be empty"}

    if len(title) > 200:
        return {"success": False, "error": "Title must be 200 characters or less"}

    # Create task
    task = Task(
        user_id=user_id,
        title=title,
        description=description.strip() if description else None
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "success": True,
        "task": {
            "id": str(task.id),
            "title": task.title,
            "description": task.description,
            "is_completed": task.is_completed,
            "created_at": task.created_at.isoformat()
        },
        "message": f"Created task: {task.title}"
    }


async def _list_tasks(db: Session, user_id: UUID, args: dict) -> dict:
    """List user's tasks with optional status filter."""
    status = args.get("status", "all")

    # Query tasks
    statement = select(Task).where(Task.user_id == user_id)

    if status == "pending":
        statement = statement.where(Task.is_completed == False)
    elif status == "completed":
        statement = statement.where(Task.is_completed == True)

    statement = statement.order_by(Task.created_at.desc())
    tasks = db.exec(statement).all()

    return {
        "success": True,
        "tasks": [
            {
                "id": str(t.id),
                "title": t.title,
                "description": t.description,
                "is_completed": t.is_completed,
                "created_at": t.created_at.isoformat(),
                "completed_at": t.completed_at.isoformat() if t.completed_at else None
            }
            for t in tasks
        ],
        "count": len(tasks),
        "filter": status,
        "message": f"Found {len(tasks)} {status} task(s)"
    }


async def _update_task(db: Session, user_id: UUID, args: dict) -> dict:
    """Update an existing task."""
    task_id = args.get("task_id")
    title = args.get("title")
    description = args.get("description")

    if not task_id:
        return {"success": False, "error": "Task ID is required"}

    if title is None and description is None:
        return {"success": False, "error": "Must provide title or description to update"}

    # Find task
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        return {"success": False, "error": f"Invalid task ID format: {task_id}"}

    task = db.exec(
        select(Task).where(Task.id == task_uuid, Task.user_id == user_id)
    ).first()

    if not task:
        return {"success": False, "error": f"Task {task_id} not found"}

    # Update fields
    if title is not None:
        title = title.strip()
        if not title:
            return {"success": False, "error": "Title cannot be empty"}
        if len(title) > 200:
            return {"success": False, "error": "Title must be 200 characters or less"}
        task.title = title

    if description is not None:
        task.description = description.strip() if description else None

    task.updated_at = datetime.utcnow()
    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "success": True,
        "task": {
            "id": str(task.id),
            "title": task.title,
            "description": task.description,
            "is_completed": task.is_completed
        },
        "message": f"Updated task: {task.title}"
    }


async def _delete_task(db: Session, user_id: UUID, args: dict) -> dict:
    """Delete a task permanently."""
    task_id = args.get("task_id")

    if not task_id:
        return {"success": False, "error": "Task ID is required"}

    # Find task
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        return {"success": False, "error": f"Invalid task ID format: {task_id}"}

    task = db.exec(
        select(Task).where(Task.id == task_uuid, Task.user_id == user_id)
    ).first()

    if not task:
        return {"success": False, "error": f"Task {task_id} not found"}

    task_title = task.title
    db.delete(task)
    db.commit()

    return {
        "success": True,
        "deleted_task_id": task_id,
        "message": f"Deleted task: {task_title}"
    }


async def _complete_task(db: Session, user_id: UUID, args: dict) -> dict:
    """Mark a task as complete or incomplete."""
    task_id = args.get("task_id")
    is_completed = args.get("is_completed", True)

    if not task_id:
        return {"success": False, "error": "Task ID is required"}

    # Find task
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        return {"success": False, "error": f"Invalid task ID format: {task_id}"}

    task = db.exec(
        select(Task).where(Task.id == task_uuid, Task.user_id == user_id)
    ).first()

    if not task:
        return {"success": False, "error": f"Task {task_id} not found"}

    # Update completion status
    task.is_completed = is_completed
    task.completed_at = datetime.utcnow() if is_completed else None
    task.updated_at = datetime.utcnow()
    db.add(task)
    db.commit()
    db.refresh(task)

    status = "completed" if is_completed else "marked incomplete"
    return {
        "success": True,
        "task": {
            "id": str(task.id),
            "title": task.title,
            "is_completed": task.is_completed,
            "completed_at": task.completed_at.isoformat() if task.completed_at else None
        },
        "message": f"Task '{task.title}' {status}"
    }
