# Phase 3: AI Chatbot - Overview

## Objective

Create an AI-powered chatbot interface that enables natural language interaction with the todo system using OpenAI Agents SDK, Model Context Protocol (MCP), and OpenAI ChatKit.

## Goals

1. Implement MCP server exposing task operations as tools
2. Integrate OpenAI Agents SDK for natural language understanding
3. Create conversational interface using OpenAI ChatKit
4. Enable context-aware multi-turn conversations
5. Persist conversation history in database

## Feature Levels

### Basic Level (MVP)
- Natural language todo creation ("Add a task to buy groceries")
- Task listing and querying ("Show me all my tasks", "What's pending?")
- Task completion ("Mark task 3 as complete")
- Task deletion ("Delete the meeting task")
- Task updates ("Change task 1 to 'Call mom tonight'")
- Conversation history display
- Real-time message streaming

### Intermediate Level
- Multi-turn conversations with context
- Complex query understanding (filters, status-based)
- Batch operations via natural language
- Error recovery and clarification
- Conversation persistence across sessions

### Advanced Level
- Proactive suggestions
- Natural language scheduling
- Smart categorization
- Productivity insights

## Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | OpenAI ChatKit, React, Next.js |
| Backend | FastAPI, OpenAI Agents SDK |
| MCP Server | Official MCP SDK (Python) |
| AI Model | OpenAI GPT-4 / gpt-3.5-turbo |
| Database | Neon PostgreSQL (extended schema) |
| Auth | JWT (from Phase 2) |

## MCP Tools

| Tool | Description |
|------|-------------|
| `add_task` | Create a new task with title and optional description |
| `list_tasks` | List tasks with optional status filter |
| `update_task` | Update task title or description |
| `delete_task` | Delete a task by ID |
| `complete_task` | Mark a task as complete/incomplete |

## Architecture Principles

1. **Stateless Server**: No conversation state held in memory
2. **Database Persistence**: All conversation context stored in PostgreSQL
3. **MCP Standardization**: Tools follow Model Context Protocol
4. **Tool Composition**: AI can chain multiple tool calls
5. **JWT Authentication**: User identification via existing auth system

## Deliverables

1. MCP server with task operation tools
2. OpenAI Agents SDK integration
3. ChatKit-based chat interface
4. Conversation and message database tables
5. Updated API with chat endpoint

## Success Criteria

- Natural language commands work accurately for all basic operations
- Multi-turn conversations maintain context
- Response time <3 seconds for typical queries
- Graceful handling of unclear requests
- Conversation history persists across sessions
- Deployed and accessible chatbot interface
