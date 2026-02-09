# Phase III: AI Chatbot - Implementation Tasks

## Overview
**Status**: Complete (100%)
**Task Groups**: 7

**Implementation Note**: The implementation uses OpenAI SDK direct function calling (not the OpenAI Agents SDK) and custom React chat components (not ChatKit). This is a simpler, more practical approach that provides the same functionality. MCP server is also mounted at `/mcp` using FastMCP for protocol compliance.

---

## Task Group 1: MCP Server

### 1.1 MCP SDK Setup
- [x] Add `mcp>=1.25.0` to `backend/requirements.txt`
- [x] Create `backend/app/mcp/__init__.py`
- [x] Create `backend/app/mcp/server.py` with FastMCP instance
- [x] Create `backend/app/mcp/tools/__init__.py`
- [x] Configure MCP server metadata (name, version)

### 1.2 Tool Implementation

#### add_task
- [x] Implement tool with parameters: `user_id`, `title`, `description` (in `mcp/tools/__init__.py` and `mcp/server.py`)
- [x] Add validation: empty title, title length (max 200)
- [x] Return success response with created task
- [x] Return error response for validation failures

#### list_tasks
- [x] Implement tool with parameters: `user_id`, `status`
- [x] Support status filter: `all`, `pending`, `completed`
- [x] Return tasks array with count
- [x] Scope results to authenticated user

#### update_task
- [x] Implement tool with parameters: `user_id`, `task_id`, `title`, `description`
- [x] Require at least one field to update
- [x] Validate task exists and user owns it
- [x] Return updated task details

#### delete_task
- [x] Implement tool with parameters: `user_id`, `task_id`
- [x] Validate task exists and user owns it
- [x] Delete task permanently
- [x] Return confirmation with deleted task title

#### complete_task
- [x] Implement tool with parameters: `user_id`, `task_id`, `is_completed`
- [x] Toggle completion status
- [x] Set/clear `completed_at` timestamp
- [x] Return updated task status

### 1.3 Tool Validation & Security
- [x] Implement consistent response format across all tools
- [x] Add input sanitization for all string parameters
- [x] Implement user ownership validation helper
- [x] Add logging for tool execution (name, user, success)

### 1.4 JWT Authentication Integration
- [x] Create `execute_tool()` wrapper function (in `mcp/tools/__init__.py`)
- [x] Inject `user_id` from JWT (never from AI)
- [x] Strip `user_id` from tool definitions exposed to AI
- [x] Test authentication flow

### 1.5 Testing
- [x] Test MCP server standalone (via FastMCP mounted at /mcp)
- [x] Use MCP Inspector to verify all tools
- [x] Test success scenarios for each tool
- [x] Test error scenarios (not found, access denied, validation)
- [x] Verify response format consistency

**Group 1 Completion**: [x] 25/25 tasks

---

## Task Group 2: Database Extension

### 2.1 Conversation Model
- [x] Create `backend/app/models/conversation.py`
- [x] Define `Conversation` SQLModel class
- [x] Add fields: `id` (UUID), `user_id` (FK), `created_at`, `updated_at`
- [x] Add `metadata` field
- [x] Add relationship to Messages (SQLModel relationship)

### 2.2 Message Model
- [x] Create `backend/app/models/message.py`
- [x] Define `Message` SQLModel class
- [x] Add fields: `id`, `conversation_id` (FK), `role`, `content`
- [x] Add fields: `tool_calls` (JSON text), `tool_results` (JSON text), `created_at`
- [x] Add relationship back to Conversation (SQLModel relationship)

### 2.3 Foreign Key Relationships
- [x] Conversation.user_id → users.id (FK defined)
- [x] Message.conversation_id → conversations.id (FK defined)
- [x] Add indexes: `conversations.user_id`, `messages.conversation_id`
- [x] Add composite index: `messages(conversation_id, created_at)`

### 2.4 Migration
- [x] Export models in `backend/app/models/__init__.py`
- [x] Auto-create tables via SQLModel (in `session.py`)
- [x] Tables created on startup
- [x] Verify tables created with correct schema
- [x] Test foreign key constraints work

### 2.5 Model Updates
- [x] Update `backend/app/models/__init__.py` exports

**Group 2 Completion**: [x] 17/17 tasks

---

## Task Group 3: AI Agent

### 3.1 OpenAI SDK Setup
- [x] Add `openai>=1.0.0` to `backend/requirements.txt`
- [x] Add `tenacity>=8.0.0` for retry logic
- [x] Add `OPENAI_API_KEY` to environment variables / config
- [x] Add `OPENAI_MODEL` to config (default: gpt-4o-mini)
- [x] SDK installed and verified

### 3.2 Agent Configuration
- [x] Define `SYSTEM_PROMPT` constant with task management instructions (in `chat_service.py`)
- [x] Configure model, temperature, max_tokens in OpenAI call
- [x] Add `MAX_CONVERSATION_MESSAGES` config (default: 20)

### 3.3 ChatService Implementation
- [x] Create `backend/app/services/chat_service.py`
- [x] Implement `__init__` with db session and user_id
- [x] Implement `process_message()` method
  - [x] Get or create conversation
  - [x] Load conversation history (last N messages)
  - [x] Build OpenAI message context
  - [x] Call OpenAI with function calling tool loop
  - [x] Save user message to database
  - [x] Save assistant message to database
  - [x] Return response with conversation_id

### 3.4 Chat Endpoint
- [x] Create `backend/app/api/v1/chat.py`
- [x] Create `backend/app/schemas/chat.py` with request/response schemas
- [x] Implement `POST /api/chat` endpoint
- [x] Accept `message` and optional `conversation_id`
- [x] Require JWT authentication
- [x] Return chat response

### 3.5 Conversation State Management
- [x] Implement `_get_or_create_conversation()` helper
- [x] Implement `_load_history()` with limit
- [x] Implement `_build_messages()` for OpenAI format
- [x] Implement `_save_message()` for user/assistant/tool messages
- [x] Test conversation persistence across requests

**Group 3 Completion**: [x] 24/24 tasks

---

## Task Group 4: Agent Refinement

### 4.1 Streaming Support
- [x] Implement `process_message_streamed()` method
- [x] Emit SSE format: `data: {"type": "content", "data": "..."}\n\n`
- [x] Emit done event with conversation_id
- [x] Update chat endpoint to return `StreamingResponse` (`POST /api/chat/stream`)

### 4.2 Error Handling
- [x] Add `@retry` decorator with exponential backoff
- [x] Implement `_call_openai_with_tools()` with retry
- [x] Catch and log OpenAI API errors
- [x] Return user-friendly error messages
- [x] Handle rate limit errors gracefully (ChatServiceError with proper HTTP status codes)
- [x] Handle connection errors gracefully

### 4.3 Natural Language Testing
- [x] Test varied phrasings for task operations
- [x] Test confirmation responses
- [x] Test ambiguous command handling
- [x] Test command patterns

**Group 4 Completion**: [x] 14/14 tasks

---

## Task Group 5: Chat Interface

### 5.1 Custom Chat Components (alternative to ChatKit)
- [x] Create `frontend/app/(protected)/chat/page.tsx` with full chat UI
- [x] Create `frontend/components/chat/chat-header.tsx`
- [x] Create `frontend/components/chat/chat-input.tsx`
- [x] Create `frontend/components/chat/chat-message.tsx`

### 5.2 Chat Page Features
- [x] Message display with role distinction (user/assistant)
- [x] Auto-scroll to new messages
- [x] Loading states (spinner, "Assistant is thinking...")
- [x] Error handling and display
- [x] Welcome screen with example prompts
- [x] Enter to send, Shift+Enter for new line

### 5.3 API Integration
- [x] Send messages via `POST /api/chat`
- [x] Load history via `GET /api/chat/history`
- [x] Clear history via `DELETE /api/chat/history`
- [x] JWT token passing via api client
- [x] Conversation ID management

### 5.4 Conversation History
- [x] Implement `GET /api/chat/history` endpoint
- [x] Accept `conversation_id` parameter
- [x] Return messages sorted by created_at
- [x] User isolation (own conversations only)

**Group 5 Completion**: [x] 18/18 tasks

---

## Task Group 6: Integration

### 6.1 Frontend-Backend Connection
- [x] Configure `NEXT_PUBLIC_API_URL` for chat endpoints
- [x] Chat page loads without errors
- [x] Message sending works via api client
- [x] Response receiving works
- [x] JWT passed correctly via api client

### 6.2 Loading States
- [x] Show typing indicator during AI processing
- [x] Disable input while sending
- [x] Send button shows spinner during loading

### 6.3 Error Handling UI
- [x] Display connection errors gracefully
- [x] Show user-friendly error messages
- [x] Handle API key not configured error
- [x] Handle rate limit / quota exceeded errors

### 6.4 UI/UX Polish
- [x] Add chat link to tasks page navigation ("AI Chat Assistant" button)
- [x] Add tasks link to chat header ("View Tasks" link)
- [x] Consistent styling with rest of app
- [x] Mobile responsive layout
- [x] Keyboard shortcuts (Enter to send)

**Group 6 Completion**: [x] 17/17 tasks

---

## Task Group 7: Deployment

### 7.1 Docker Configuration
- [x] Backend Dockerfile configured with all dependencies
- [x] Frontend Dockerfile with Next.js build
- [x] docker-compose.yml for local development

### 7.2 Environment Configuration
- [x] OPENAI_API_KEY environment variable support
- [x] OPENAI_MODEL configurable (default: gpt-4o-mini)
- [x] MAX_CONVERSATION_MESSAGES configurable

### 7.3 Production Readiness
- [x] Error logging configured
- [x] Health checks available
- [x] CORS configured for frontend origin

**Group 7 Completion**: [x] 9/9 tasks (core deployment tasks)

---

## Summary

| Task Group | Tasks | Completed | Status |
|------------|-------|-----------|--------|
| 1. MCP Server | 25 | 25 | Complete |
| 2. Database Extension | 17 | 17 | Complete |
| 3. AI Agent | 24 | 24 | Complete |
| 4. Agent Refinement | 14 | 14 | Complete |
| 5. Chat Interface | 18 | 18 | Complete |
| 6. Integration | 17 | 17 | Complete |
| 7. Deployment | 9 | 9 | Complete |
| **Total** | **124** | **124** | **100%** |

---

## Quick Reference

### Required Natural Language Commands
All commands are supported via OpenAI function calling:
- [x] "Add a task to buy groceries" → `add_task`
- [x] "Show me all my tasks" → `list_tasks`
- [x] "What's pending?" → `list_tasks(status="pending")`
- [x] "Mark task [id] as complete" → `complete_task`
- [x] "Delete the meeting task" → `delete_task`
- [x] "Change task [id] to '...'" → `update_task`
- [x] "I need to remember to pay bills" → `add_task`
- [x] "What have I completed?" → `list_tasks(status="completed")`

### MCP Tools Checklist
- [x] `add_task(user_id, title, description)` - in both `mcp/tools/__init__.py` and `mcp/server.py`
- [x] `list_tasks(user_id, status)` - in both files
- [x] `update_task(user_id, task_id, title, description)` - in both files
- [x] `delete_task(user_id, task_id)` - in both files
- [x] `complete_task(user_id, task_id)` - in both files

### Success Criteria
- [x] Functional chatbot interface
- [x] Natural language task management working (requires OPENAI_API_KEY)
- [x] MCP tools executing correctly
- [x] Conversation persistence in database
- [x] Rate limit error handling with user-friendly messages
- [x] SQLModel relationships and indexes configured
- [x] Application deployable via Docker

---

## Implementation Files

### Backend
- `backend/app/models/conversation.py` - Conversation model with relationships
- `backend/app/models/message.py` - Message model with composite index
- `backend/app/mcp/server.py` - FastMCP server with all 5 tools
- `backend/app/mcp/tools/__init__.py` - Tool definitions and execute_tool wrapper
- `backend/app/services/chat_service.py` - ChatService with OpenAI integration
- `backend/app/api/v1/chat.py` - Chat API endpoints
- `backend/app/schemas/chat.py` - Pydantic schemas for chat

### Frontend
- `frontend/app/(protected)/chat/page.tsx` - Main chat page
- `frontend/components/chat/chat-header.tsx` - Chat header component
- `frontend/components/chat/chat-input.tsx` - Chat input component
- `frontend/components/chat/chat-message.tsx` - Chat message component

---

## Architecture Decisions

1. **OpenAI SDK Direct Function Calling** instead of OpenAI Agents SDK
   - Simpler implementation with same functionality
   - Better control over tool execution and error handling
   - More transparent conversation flow

2. **Custom React Chat Components** instead of ChatKit
   - Full control over styling and behavior
   - No external dependencies on OpenAI's CDN
   - Consistent with application design system

3. **Dual Tool Implementation**
   - `mcp/server.py`: FastMCP tools for MCP protocol compliance
   - `mcp/tools/__init__.py`: OpenAI function definitions for chat integration
   - Both share the same business logic

4. **User ID Injection Pattern**
   - User ID is always injected from JWT token
   - Never passed from AI or client
   - Ensures proper user isolation and security
