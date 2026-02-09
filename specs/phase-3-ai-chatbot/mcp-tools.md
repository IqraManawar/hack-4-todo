# Phase 3: AI Chatbot - MCP Tools Specification

## Overview

This document specifies the Model Context Protocol (MCP) tools that expose task operations to the AI agent. All tools are implemented using the Official MCP SDK for Python.

## MCP Server Configuration

```python
from mcp import Server
from mcp.types import Tool, TextContent

server = Server("todo-mcp-server")

# Server metadata
SERVER_INFO = {
    "name": "todo-mcp-server",
    "version": "1.0.0",
    "description": "MCP server for todo task management"
}
```

## Tool Definitions

### add_task

Creates a new task for the authenticated user.

**Definition:**
```json
{
  "name": "add_task",
  "description": "Create a new task for the user. Use this when the user wants to add, create, or remember something.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "The authenticated user's ID (provided by system)"
      },
      "title": {
        "type": "string",
        "description": "The title/name of the task (required)",
        "maxLength": 200
      },
      "description": {
        "type": "string",
        "description": "Optional detailed description of the task",
        "maxLength": 1000
      }
    },
    "required": ["user_id", "title"]
  }
}
```

**Implementation:**
```python
@server.tool("add_task")
async def add_task(user_id: str, title: str, description: str = None) -> dict:
    """Create a new task for the user."""
    # Validate inputs
    if not title or len(title.strip()) == 0:
        return {"success": False, "error": "Title cannot be empty"}

    if len(title) > 200:
        return {"success": False, "error": "Title must be 200 characters or less"}

    # Create task using Phase 2 service
    task = await task_service.create(
        user_id=user_id,
        title=title.strip(),
        description=description.strip() if description else None
    )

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
```

**Example Usage:**
| User Input | Tool Call |
|------------|-----------|
| "Add a task to buy groceries" | `add_task(title="buy groceries")` |
| "I need to remember to call mom" | `add_task(title="call mom")` |
| "Create task: finish report, details: Q4 sales analysis" | `add_task(title="finish report", description="Q4 sales analysis")` |

---

### list_tasks

Lists user's tasks with optional status filtering.

**Definition:**
```json
{
  "name": "list_tasks",
  "description": "List the user's tasks. Can filter by status: all, pending (incomplete), or completed.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "The authenticated user's ID (provided by system)"
      },
      "status": {
        "type": "string",
        "description": "Filter tasks by status",
        "enum": ["all", "pending", "completed"],
        "default": "all"
      }
    },
    "required": ["user_id"]
  }
}
```

**Implementation:**
```python
@server.tool("list_tasks")
async def list_tasks(user_id: str, status: str = "all") -> dict:
    """List user's tasks with optional status filter."""
    # Validate status
    if status not in ["all", "pending", "completed"]:
        status = "all"

    # Get tasks using Phase 2 service
    tasks = await task_service.list_by_user(user_id=user_id)

    # Apply filter
    if status == "pending":
        tasks = [t for t in tasks if not t.is_completed]
    elif status == "completed":
        tasks = [t for t in tasks if t.is_completed]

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
```

**Example Usage:**
| User Input | Tool Call |
|------------|-----------|
| "Show me all my tasks" | `list_tasks(status="all")` |
| "What's pending?" | `list_tasks(status="pending")` |
| "What have I completed?" | `list_tasks(status="completed")` |
| "List my todos" | `list_tasks(status="all")` |

---

### update_task

Updates an existing task's title or description.

**Definition:**
```json
{
  "name": "update_task",
  "description": "Update a task's title or description. Requires the task ID.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "The authenticated user's ID (provided by system)"
      },
      "task_id": {
        "type": "string",
        "description": "The ID of the task to update"
      },
      "title": {
        "type": "string",
        "description": "New title for the task",
        "maxLength": 200
      },
      "description": {
        "type": "string",
        "description": "New description for the task",
        "maxLength": 1000
      }
    },
    "required": ["user_id", "task_id"]
  }
}
```

**Implementation:**
```python
@server.tool("update_task")
async def update_task(
    user_id: str,
    task_id: str,
    title: str = None,
    description: str = None
) -> dict:
    """Update an existing task."""
    # Validate at least one field is provided
    if title is None and description is None:
        return {"success": False, "error": "Must provide title or description to update"}

    # Get task and verify ownership
    task = await task_service.get(task_id=task_id)
    if not task:
        return {"success": False, "error": f"Task {task_id} not found"}

    if str(task.user_id) != user_id:
        return {"success": False, "error": "Access denied"}

    # Update task
    update_data = {}
    if title is not None:
        if len(title.strip()) == 0:
            return {"success": False, "error": "Title cannot be empty"}
        update_data["title"] = title.strip()
    if description is not None:
        update_data["description"] = description.strip() if description else None

    updated_task = await task_service.update(task_id=task_id, **update_data)

    return {
        "success": True,
        "task": {
            "id": str(updated_task.id),
            "title": updated_task.title,
            "description": updated_task.description,
            "is_completed": updated_task.is_completed
        },
        "message": f"Updated task: {updated_task.title}"
    }
```

**Example Usage:**
| User Input | Tool Call |
|------------|-----------|
| "Change task 1 to 'Call mom tonight'" | `update_task(task_id="1", title="Call mom tonight")` |
| "Update the groceries task description to 'milk, eggs, bread'" | `update_task(task_id="...", description="milk, eggs, bread")` |
| "Rename task 3" | Agent asks for new title, then calls `update_task` |

---

### delete_task

Deletes a task by ID.

**Definition:**
```json
{
  "name": "delete_task",
  "description": "Permanently delete a task. Use with caution - this cannot be undone.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "The authenticated user's ID (provided by system)"
      },
      "task_id": {
        "type": "string",
        "description": "The ID of the task to delete"
      }
    },
    "required": ["user_id", "task_id"]
  }
}
```

**Implementation:**
```python
@server.tool("delete_task")
async def delete_task(user_id: str, task_id: str) -> dict:
    """Delete a task permanently."""
    # Get task and verify ownership
    task = await task_service.get(task_id=task_id)
    if not task:
        return {"success": False, "error": f"Task {task_id} not found"}

    if str(task.user_id) != user_id:
        return {"success": False, "error": "Access denied"}

    # Store title for confirmation message
    task_title = task.title

    # Delete task
    await task_service.delete(task_id=task_id)

    return {
        "success": True,
        "deleted_task_id": task_id,
        "message": f"Deleted task: {task_title}"
    }
```

**Example Usage:**
| User Input | Tool Call |
|------------|-----------|
| "Delete task 3" | `delete_task(task_id="3")` |
| "Remove the meeting task" | Agent finds task by title, then `delete_task(task_id="...")` |
| "Cancel the groceries task" | Agent finds task by title, then `delete_task(task_id="...")` |

---

### complete_task

Marks a task as complete or incomplete.

**Definition:**
```json
{
  "name": "complete_task",
  "description": "Mark a task as complete or incomplete (toggle completion status).",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "The authenticated user's ID (provided by system)"
      },
      "task_id": {
        "type": "string",
        "description": "The ID of the task to mark complete/incomplete"
      },
      "is_completed": {
        "type": "boolean",
        "description": "Set to true to mark complete, false to mark incomplete",
        "default": true
      }
    },
    "required": ["user_id", "task_id"]
  }
}
```

**Implementation:**
```python
@server.tool("complete_task")
async def complete_task(
    user_id: str,
    task_id: str,
    is_completed: bool = True
) -> dict:
    """Mark a task as complete or incomplete."""
    # Get task and verify ownership
    task = await task_service.get(task_id=task_id)
    if not task:
        return {"success": False, "error": f"Task {task_id} not found"}

    if str(task.user_id) != user_id:
        return {"success": False, "error": "Access denied"}

    # Update completion status
    updated_task = await task_service.update(
        task_id=task_id,
        is_completed=is_completed,
        completed_at=datetime.utcnow() if is_completed else None
    )

    status = "completed" if is_completed else "marked incomplete"
    return {
        "success": True,
        "task": {
            "id": str(updated_task.id),
            "title": updated_task.title,
            "is_completed": updated_task.is_completed,
            "completed_at": updated_task.completed_at.isoformat() if updated_task.completed_at else None
        },
        "message": f"Task '{updated_task.title}' {status}"
    }
```

**Example Usage:**
| User Input | Tool Call |
|------------|-----------|
| "Mark task 3 as complete" | `complete_task(task_id="3", is_completed=true)` |
| "I finished the groceries" | Agent finds task, then `complete_task(task_id="...", is_completed=true)` |
| "Done with calling mom" | Agent finds task, then `complete_task(task_id="...", is_completed=true)` |
| "Undo completing task 2" | `complete_task(task_id="2", is_completed=false)` |

---

## Tool Registration

All tools are registered with the MCP server at startup:

```python
# mcp/server.py
from mcp import Server

def create_mcp_server(task_service: TaskService) -> Server:
    """Create and configure the MCP server with all tools."""
    server = Server("todo-mcp-server")

    @server.tool("add_task")
    async def add_task(...): ...

    @server.tool("list_tasks")
    async def list_tasks(...): ...

    @server.tool("update_task")
    async def update_task(...): ...

    @server.tool("delete_task")
    async def delete_task(...): ...

    @server.tool("complete_task")
    async def complete_task(...): ...

    return server
```

## OpenAI Function Calling Format

The MCP tools are converted to OpenAI function calling format for the Agents SDK:

```python
def get_openai_tools() -> list:
    """Convert MCP tools to OpenAI function format."""
    return [
        {
            "type": "function",
            "function": {
                "name": "add_task",
                "description": "Create a new task for the user",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Task title"},
                        "description": {"type": "string", "description": "Task description"}
                    },
                    "required": ["title"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "list_tasks",
                "description": "List user's tasks with optional status filter",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["all", "pending", "completed"],
                            "description": "Filter by status (default: all)"
                        }
                    }
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "update_task",
                "description": "Update a task's title or description",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {"type": "string", "description": "Task ID to update"},
                        "title": {"type": "string", "description": "New title"},
                        "description": {"type": "string", "description": "New description"}
                    },
                    "required": ["task_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_task",
                "description": "Delete a task permanently",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {"type": "string", "description": "Task ID to delete"}
                    },
                    "required": ["task_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "complete_task",
                "description": "Mark a task as complete or incomplete",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {"type": "string", "description": "Task ID"},
                        "is_completed": {"type": "boolean", "description": "Completion status"}
                    },
                    "required": ["task_id"]
                }
            }
        }
    ]
```

Note: `user_id` is injected by the ChatService and not exposed to the AI.

## Tool Chaining Examples

### Complex Query with Action

**User:** "Complete all my grocery shopping tasks"

**Tool Chain:**
1. `list_tasks(status="pending")` - Find all pending tasks
2. Agent identifies grocery-related tasks from results
3. `complete_task(task_id="1")` - Complete first matching task
4. `complete_task(task_id="4")` - Complete second matching task

### Context-Aware Update

**User:** "Change that to 'Call mom tonight'"

**Context:** Previous message referenced task #5

**Tool Chain:**
1. Agent uses context to identify task #5
2. `update_task(task_id="5", title="Call mom tonight")`

### Find and Delete

**User:** "Delete the meeting task"

**Tool Chain:**
1. `list_tasks(status="all")` - Find task containing "meeting"
2. Agent identifies the matching task
3. `delete_task(task_id="...")` - Delete the found task

---

## Error Handling

All tools return a consistent response format:

**Success Response:**
```json
{
  "success": true,
  "task": { ... },
  "message": "Human-readable success message"
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Human-readable error message"
}
```

### Common Error Codes

| Error | Message |
|-------|---------|
| Task not found | "Task {task_id} not found" |
| Access denied | "Access denied" |
| Validation error | "Title cannot be empty" |
| Missing parameter | "Must provide title or description to update" |

---

## Security

1. **User ID Injection**: `user_id` is provided by ChatService from JWT, never from AI
2. **Ownership Validation**: All tools verify task belongs to user before operations
3. **Input Validation**: All inputs are validated before database operations
4. **Audit Logging**: Tool executions are logged for debugging and audit

```python
# Security wrapper
async def execute_tool_secure(tool_name: str, user_id: str, args: dict):
    """Execute tool with security checks."""
    # Inject authenticated user_id
    args["user_id"] = user_id

    # Log execution
    logger.info(f"Tool: {tool_name}, User: {user_id}, Args: {args}")

    # Execute tool
    result = await mcp_server.call_tool(tool_name, args)

    # Log result
    logger.info(f"Tool: {tool_name}, Success: {result.get('success')}")

    return result
```
