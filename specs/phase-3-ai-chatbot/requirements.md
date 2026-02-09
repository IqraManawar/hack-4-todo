# Phase 3: AI Chatbot - Requirements

## Functional Requirements

### FR-1: Natural Language Understanding

#### FR-1.1: Intent Recognition
The chatbot must recognize these intent categories:

| Intent | Example Phrases |
|--------|----------------|
| Create | "Add a task to...", "I need to remember to...", "Create task..." |
| List | "Show me all my tasks", "What's pending?", "List my todos" |
| Complete | "Mark task X as complete", "I finished...", "Done with..." |
| Update | "Change task X to...", "Update...", "Rename..." |
| Delete | "Delete the X task", "Remove...", "Cancel..." |
| Query | "What have I completed?", "How many tasks?", "Any urgent tasks?" |

#### FR-1.2: Entity Extraction
- Extract task titles from natural language
- Parse task IDs from references ("task 3", "the meeting task")
- Identify status filters (pending, completed, all)
- Extract descriptions when provided

#### FR-1.3: Ambiguity Handling
- Ask for clarification when intent is unclear
- Confirm destructive actions (delete)
- Handle references to previous context ("that one", "the first task")

### FR-2: MCP Tool Integration

#### FR-2.1: Tool Definitions
Implement these MCP tools with the Official MCP SDK:

**add_task**
```json
{
  "name": "add_task",
  "description": "Create a new task for the user",
  "parameters": {
    "user_id": { "type": "string", "required": true },
    "title": { "type": "string", "required": true, "maxLength": 200 },
    "description": { "type": "string", "required": false, "maxLength": 1000 }
  }
}
```

**list_tasks**
```json
{
  "name": "list_tasks",
  "description": "List user's tasks with optional status filter",
  "parameters": {
    "user_id": { "type": "string", "required": true },
    "status": { "type": "string", "enum": ["all", "pending", "completed"], "default": "all" }
  }
}
```

**update_task**
```json
{
  "name": "update_task",
  "description": "Update an existing task's title or description",
  "parameters": {
    "user_id": { "type": "string", "required": true },
    "task_id": { "type": "string", "required": true },
    "title": { "type": "string", "required": false, "maxLength": 200 },
    "description": { "type": "string", "required": false, "maxLength": 1000 }
  }
}
```

**delete_task**
```json
{
  "name": "delete_task",
  "description": "Delete a task by ID",
  "parameters": {
    "user_id": { "type": "string", "required": true },
    "task_id": { "type": "string", "required": true }
  }
}
```

**complete_task**
```json
{
  "name": "complete_task",
  "description": "Mark a task as complete or incomplete",
  "parameters": {
    "user_id": { "type": "string", "required": true },
    "task_id": { "type": "string", "required": true },
    "is_completed": { "type": "boolean", "default": true }
  }
}
```

#### FR-2.2: Tool Execution
- Execute tools based on AI agent decisions
- Return structured results to the agent
- Handle tool errors with descriptive messages
- Support tool chaining (multiple tools in one turn)

#### FR-2.3: Tool Security
- Validate user_id matches authenticated user
- Prevent access to other users' tasks
- Validate task ownership before operations
- Log all tool executions for audit

### FR-3: Chat Interface (OpenAI ChatKit)

#### FR-3.1: Message Display
- Show conversation history with user/assistant distinction
- Display timestamps for messages
- Format task data in readable cards/lists
- Show typing/loading indicators during AI processing

#### FR-3.2: Input Handling
- Text input field with send button
- Enter key to send (Shift+Enter for newline)
- Disable input while processing
- Character limit feedback (optional)

#### FR-3.3: Streaming Responses
- Display AI responses as they stream
- Show tool execution status
- Update UI when tool results arrive
- Handle stream interruptions gracefully

#### FR-3.4: Quick Actions (Optional)
- Suggested prompts for new users
- "Show tasks", "Add task", "What's pending?"

### FR-4: Conversation Management

#### FR-4.1: Context Persistence
- Store all messages in database
- Load conversation history on page load
- Maintain context across browser refresh
- Support conversation continuation after restart

#### FR-4.2: Conversation Lifecycle
- Auto-create conversation on first message
- Load existing conversation for user
- Option to start new conversation (clear history)
- Limit history to last N messages for token efficiency

#### FR-4.3: Multi-Turn Support
- Reference previous messages in context
- Track mentioned tasks across turns
- Handle follow-up questions ("What about the first one?")
- Support corrections ("No, I meant the other task")

### FR-5: API Endpoint

#### FR-5.1: Chat Endpoint
```
POST /api/chat
Authorization: Bearer <jwt_token>
Content-Type: application/json

Request:
{
  "message": "Add a task to buy groceries",
  "conversation_id": "uuid" (optional, creates new if omitted)
}

Response (streaming):
{
  "conversation_id": "uuid",
  "message_id": "uuid",
  "content": "I've added...",
  "tool_calls": [...],
  "done": true
}
```

#### FR-5.2: History Endpoint
```
GET /api/chat/history?conversation_id=uuid
Authorization: Bearer <jwt_token>

Response:
{
  "conversation_id": "uuid",
  "messages": [
    { "role": "user", "content": "...", "timestamp": "..." },
    { "role": "assistant", "content": "...", "timestamp": "..." }
  ]
}
```

## Non-Functional Requirements

### NFR-1: Performance
- Response time <3 seconds for 95% of requests
- Streaming responses start within 500ms
- Handle concurrent users efficiently
- Efficient database queries for history

### NFR-2: Reliability
- Graceful degradation on API errors
- Retry logic for transient failures
- Clear error messages to users
- No data loss on failures

### NFR-3: Security
- JWT authentication required for all chat endpoints
- User isolation (users only see their conversations/tasks)
- Input sanitization
- Rate limiting (optional)

### NFR-4: User Experience
- Conversational, helpful tone
- Concise but informative responses
- Clear confirmation for actions taken
- Helpful suggestions when commands are unclear

### NFR-5: Scalability
- Stateless server design
- Database-backed conversation state
- No in-memory session storage
- Horizontally scalable

## Natural Language Examples

The chatbot MUST correctly handle these commands:

| User Input | Expected Behavior |
|------------|-------------------|
| "Add a task to buy groceries" | Creates task titled "buy groceries" |
| "Show me all my tasks" | Lists all user's tasks |
| "What's pending?" | Lists incomplete tasks |
| "Mark task 3 as complete" | Completes task with ID 3 |
| "Delete the meeting task" | Deletes task containing "meeting" |
| "Change task 1 to 'Call mom tonight'" | Updates task 1's title |
| "I need to remember to pay bills" | Creates task titled "pay bills" |
| "What have I completed?" | Lists completed tasks |
| "How many tasks do I have?" | Returns task count |
| "Add task: finish report, description: quarterly sales summary" | Creates task with title and description |
