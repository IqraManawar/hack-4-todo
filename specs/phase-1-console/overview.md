# Phase 1: In-Memory Console Application - Overview

## Objective

Build a command-line todo application in Python with in-memory storage that demonstrates all 5 basic CRUD operations. This serves as the foundation for the "Evolution of Todo" hackathon project.

## Context

This is Phase 1 of a 5-phase evolution:
1. **Console App (In-Memory)** ← Current Phase
2. Web Application (FastAPI + React)
3. AI Chatbot (Claude + MCP)
4. Kubernetes Deployment
5. Cloud-Native Architecture

## Goals

1. Implement all 5 basic CRUD operations
2. Create intuitive menu-driven CLI interface
3. Demonstrate spec-driven development with Claude Code
4. Establish clean Python project structure

## Core Features (Basic Level)

| # | Feature | Description |
|---|---------|-------------|
| 1 | Add Task | Create new todo with title and description |
| 2 | View Task List | Display all tasks with status indicators |
| 3 | Update Task | Modify existing task title/description |
| 4 | Delete Task | Remove task by ID with confirmation |
| 5 | Mark Complete | Toggle task completion status |

## Technology Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.13+ |
| Package Manager | UV |
| Storage | In-memory (Python data structures) |
| Development | Claude Code + Spec-Kit Plus |
| Testing | pytest (optional for Phase 1) |

## Project Structure

```
/
├── specs/                    # Specification files
│   └── phase-1-console/
├── src/                      # Python source code
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── models.py            # Task data model
│   ├── storage.py           # In-memory storage
│   └── ui.py                # CLI menu/prompts
├── README.md                # Setup instructions
├── CLAUDE.md                # Claude Code instructions
├── CONSTITUTION.md          # Project principles
└── pyproject.toml           # UV/Python config
```

## Deliverables

1. Public GitHub repository with proper structure
2. Working console application with all 5 features
3. Complete specification files in `/specs`
4. README.md with setup and usage instructions
5. 90-second demonstration video

## Success Criteria

- Application starts without errors: `uv run python src/main.py`
- Clear menu presents all 5 options
- All CRUD operations work correctly
- Data integrity maintained during operations
- User-friendly error messages
- Clean, readable Python code

## Development Constraints

- MUST use spec-driven development
- CANNOT write code manually - refine specs until Claude Code generates correctly
- MUST use UV for dependency management
- MUST follow provided project structure
