# Phase 3: AI Chatbot - Acceptance Criteria

## AC-1: Natural Language Understanding

### AC-1.1: Task Creation
- [ ] "Add a task to buy groceries" creates task titled "buy groceries"
- [ ] "I need to remember to pay bills" creates task titled "pay bills"
- [ ] "Create task: finish report" creates task titled "finish report"
- [ ] "Add task with description" creates task with description when provided
- [ ] Agent confirms task creation with title

### AC-1.2: Task Listing
- [ ] "Show me all my tasks" lists all tasks
- [ ] "What's pending?" lists incomplete tasks only
- [ ] "What have I completed?" lists completed tasks only
- [ ] "List my todos" lists all tasks
- [ ] Tasks displayed with ID, title, and status

### AC-1.3: Task Completion
- [ ] "Mark task 3 as complete" marks specified task done
- [ ] "I finished the groceries" finds and completes matching task
- [ ] "Done with task 1" marks task as complete
- [ ] Agent confirms completion with task title

### AC-1.4: Task Updates
- [ ] "Change task 1 to 'Call mom tonight'" updates task title
- [ ] "Update task 2 description to 'milk, eggs, bread'" updates description
- [ ] "Rename task 3" prompts for new title
- [ ] Agent confirms update with new values

### AC-1.5: Task Deletion
- [ ] "Delete task 3" removes specified task
- [ ] "Remove the meeting task" finds and deletes matching task
- [ ] "Cancel the groceries task" deletes matching task
- [ ] Agent confirms deletion with task title

### AC-1.6: Queries
- [ ] "How many tasks do I have?" returns task count
- [ ] "Do I have any pending tasks?" provides status summary
- [ ] Handles "what", "how many", "show me" variations

## AC-2: MCP Tools

### AC-2.1: add_task
- [ ] Creates task with title only
- [ ] Creates task with title and description
- [ ] Validates title is not empty
- [ ] Validates title length (max 200 chars)
- [ ] Returns created task details
- [ ] Injects user_id from JWT (not from AI)

### AC-2.2: list_tasks
- [ ] Returns all tasks when status="all"
- [ ] Returns only incomplete tasks when status="pending"
- [ ] Returns only completed tasks when status="completed"
- [ ] Returns task count in response
- [ ] Only returns current user's tasks

### AC-2.3: update_task
- [ ] Updates task title when provided
- [ ] Updates task description when provided
- [ ] Requires at least one field to update
- [ ] Validates task exists
- [ ] Validates user ownership
- [ ] Returns updated task

### AC-2.4: delete_task
- [ ] Deletes task by ID
- [ ] Validates task exists
- [ ] Validates user ownership
- [ ] Returns confirmation message

### AC-2.5: complete_task
- [ ] Marks task as complete (is_completed=true)
- [ ] Can mark task as incomplete (is_completed=false)
- [ ] Sets completed_at timestamp when completing
- [ ] Clears completed_at when uncompleting
- [ ] Validates task exists and ownership

## AC-3: Chat Interface (OpenAI ChatKit)

### AC-3.1: UI Components
- [ ] Message input field present and functional
- [ ] Send button triggers message send
- [ ] Enter key sends message
- [ ] Shift+Enter creates newline
- [ ] Input disabled while processing

### AC-3.2: Message Display
- [ ] User messages displayed distinctly from assistant
- [ ] Messages show in chronological order
- [ ] Timestamps visible on messages
- [ ] Typing/loading indicator during AI processing
- [ ] Auto-scroll to new messages

### AC-3.3: Streaming Responses
- [ ] Response text streams as it arrives
- [ ] Tool execution status visible
- [ ] Handles stream interruptions gracefully
- [ ] Final response fully rendered

### AC-3.4: Task Display in Chat
- [ ] Tasks formatted as readable cards/lists
- [ ] Task IDs visible for reference
- [ ] Completion status indicated (checkbox/strike)
- [ ] Long descriptions truncated appropriately

## AC-4: Conversation Management

### AC-4.1: Context Persistence
- [ ] Conversation continues after page refresh
- [ ] Previous messages loaded on page load
- [ ] Conversation ID persisted in database
- [ ] New conversation created on first message

### AC-4.2: Multi-Turn Support
- [ ] Agent remembers tasks mentioned earlier
- [ ] "that one" refers to previously mentioned task
- [ ] Follow-up questions work ("what about task 2?")
- [ ] Corrections handled ("no, I meant the other one")

### AC-4.3: History Management
- [ ] Option to start new conversation
- [ ] History limited to prevent token overflow
- [ ] Old messages pruned when limit exceeded
- [ ] Most recent messages always included

## AC-5: API Endpoints

### AC-5.1: POST /api/chat
- [ ] Accepts message and optional conversation_id
- [ ] Returns streaming response (SSE)
- [ ] Creates conversation if none provided
- [ ] Requires JWT authentication
- [ ] Returns 401 for unauthenticated requests

### AC-5.2: GET /api/chat/history
- [ ] Returns conversation messages
- [ ] Filters by conversation_id
- [ ] Only returns current user's conversations
- [ ] Messages sorted by created_at

### AC-5.3: DELETE /api/chat/history
- [ ] Clears conversation history
- [ ] Only affects current user
- [ ] Returns success confirmation

## AC-6: Database

### AC-6.1: Conversations Table
- [ ] UUID primary key generated
- [ ] user_id foreign key to users table
- [ ] created_at timestamp set on creation
- [ ] Cascade delete when user deleted

### AC-6.2: Messages Table
- [ ] UUID primary key generated
- [ ] conversation_id foreign key
- [ ] role field (user/assistant/tool)
- [ ] content stores message text
- [ ] tool_calls stores JSON when present
- [ ] tool_results stores JSON when present
- [ ] created_at timestamp set on creation

## AC-7: Error Handling

### AC-7.1: OpenAI API Errors
- [ ] Retry transient errors with backoff
- [ ] Display user-friendly error message
- [ ] Log errors for debugging
- [ ] Don't expose internal error details

### AC-7.2: Tool Execution Errors
- [ ] Task not found returns clear message
- [ ] Access denied returns clear message
- [ ] Validation errors explained to user
- [ ] Errors passed to OpenAI for natural response

### AC-7.3: Input Validation
- [ ] Empty messages rejected
- [ ] Extremely long messages truncated
- [ ] Malicious input sanitized

## AC-8: Security

### AC-8.1: Authentication
- [ ] All chat endpoints require valid JWT
- [ ] Expired tokens return 401
- [ ] Invalid tokens return 401

### AC-8.2: User Isolation
- [ ] Users only see their own conversations
- [ ] Users only see their own tasks
- [ ] Tool operations scoped to user_id from JWT

### AC-8.3: API Security
- [ ] OpenAI API key never exposed to client
- [ ] Rate limiting prevents abuse (optional)
- [ ] Input sanitized before processing

## Test Scenarios

### Scenario 1: Basic Task Management
```
User: "Add a task to buy groceries"
Bot: "I've added 'buy groceries' to your tasks!"

User: "Show me my tasks"
Bot: "Here are your tasks:
     1. buy groceries (pending)"

User: "Mark task 1 as complete"
Bot: "Done! 'buy groceries' has been marked as complete."
```

### Scenario 2: Multi-Turn Conversation
```
User: "What's pending?"
Bot: "You have 3 pending tasks:
     1. Call mom
     2. Finish report
     3. Buy milk"

User: "Complete the first one"
Bot: "Marked 'Call mom' as complete!"

User: "Delete task 3"
Bot: "Deleted 'Buy milk' from your tasks."
```

### Scenario 3: Task Update
```
User: "Change task 1 to 'Call mom tonight'"
Bot: "Updated task 1. New title: 'Call mom tonight'"
```

### Scenario 4: Error Handling
```
User: "Delete task 99"
Bot: "I couldn't find task 99. Use 'show my tasks' to see your current tasks."

User: "Complete the groceries task"
Bot: "I found multiple tasks that might match 'groceries':
     1. Buy groceries (task 2)
     2. Grocery list (task 5)
     Which one did you mean?"
```

### Scenario 5: Conversation Persistence
```
[Page refresh]

User: "What were we talking about?"
Bot: "In our previous conversation, you added 'buy groceries' to your tasks.
     Would you like to see your current task list?"
```

## Performance Criteria

| Metric | Target |
|--------|--------|
| Response time (p50) | <2 seconds |
| Response time (p95) | <3 seconds |
| Streaming start | <500ms |
| Intent accuracy | >90% |
| Tool execution success | >95% |

## Definition of Done

Phase 3 is complete when:

1. All AC-1 through AC-8 acceptance criteria are met
2. Five MCP tools fully implemented:
   - add_task
   - list_tasks
   - update_task
   - delete_task
   - complete_task
3. Chat interface using OpenAI ChatKit integrated
4. OpenAI Agents SDK processing messages
5. Conversations persisted in PostgreSQL
6. All test scenarios pass
7. Performance criteria met
8. Deployed chatbot accessible at /chat route
9. Seamless integration with Phase 2 task UI
