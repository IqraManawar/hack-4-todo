"""MCP Server for task management tools using FastMCP."""

import json
import logging
from datetime import datetime
from typing import Optional
from uuid import UUID

from mcp.server.fastmcp import FastMCP
from sqlmodel import Session, select

from app.db.session import engine
from app.models.task import Task

logger = logging.getLogger(__name__)

# Create MCP server instance
mcp = FastMCP("todo-mcp-server", json_response=True)


@mcp.tool()
def add_task(user_id: str, title: str, description: Optional[str] = None) -> dict:
    """Create a new task for the user."""
    title = title.strip()
    if not title:
        return {"success": False, "error": "Title cannot be empty"}
    if len(title) > 200:
        return {"success": False, "error": "Title must be 200 characters or less"}

    with Session(engine) as db:
        task = Task(
            user_id=UUID(user_id),
            title=title,
            description=description.strip() if description else None,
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
                "created_at": task.created_at.isoformat(),
            },
            "message": f"Created task: {task.title}",
        }


@mcp.tool()
def list_tasks(user_id: str, status: str = "all") -> dict:
    """List the user's tasks. Can filter by status: all, pending, or completed."""
    with Session(engine) as db:
        statement = select(Task).where(Task.user_id == UUID(user_id))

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
                    "completed_at": t.completed_at.isoformat() if t.completed_at else None,
                }
                for t in tasks
            ],
            "count": len(tasks),
            "filter": status,
            "message": f"Found {len(tasks)} {status} task(s)",
        }


@mcp.tool()
def update_task(
    user_id: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
) -> dict:
    """Update a task's title or description."""
    if title is None and description is None:
        return {"success": False, "error": "Must provide title or description to update"}

    try:
        task_uuid = UUID(task_id)
    except ValueError:
        return {"success": False, "error": f"Invalid task ID format: {task_id}"}

    with Session(engine) as db:
        task = db.exec(
            select(Task).where(Task.id == task_uuid, Task.user_id == UUID(user_id))
        ).first()

        if not task:
            return {"success": False, "error": f"Task {task_id} not found"}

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
                "is_completed": task.is_completed,
            },
            "message": f"Updated task: {task.title}",
        }


@mcp.tool()
def delete_task(user_id: str, task_id: str) -> dict:
    """Permanently delete a task."""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        return {"success": False, "error": f"Invalid task ID format: {task_id}"}

    with Session(engine) as db:
        task = db.exec(
            select(Task).where(Task.id == task_uuid, Task.user_id == UUID(user_id))
        ).first()

        if not task:
            return {"success": False, "error": f"Task {task_id} not found"}

        task_title = task.title
        db.delete(task)
        db.commit()

        return {
            "success": True,
            "deleted_task_id": task_id,
            "message": f"Deleted task: {task_title}",
        }


@mcp.tool()
def complete_task(
    user_id: str, task_id: str, is_completed: bool = True
) -> dict:
    """Mark a task as complete or incomplete."""
    try:
        task_uuid = UUID(task_id)
    except ValueError:
        return {"success": False, "error": f"Invalid task ID format: {task_id}"}

    with Session(engine) as db:
        task = db.exec(
            select(Task).where(Task.id == task_uuid, Task.user_id == UUID(user_id))
        ).first()

        if not task:
            return {"success": False, "error": f"Task {task_id} not found"}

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
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            },
            "message": f"Task '{task.title}' {status}",
        }


def setup_mcp(app):
    """Mount MCP server on the FastAPI application."""
    try:
        app.mount("/mcp", mcp.streamable_http_app())
        logger.info("MCP server mounted at /mcp")
    except Exception as e:
        logger.warning(f"Failed to mount MCP server: {e}. MCP endpoint will not be available.")
