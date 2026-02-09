# Phase 3: AI Chatbot - Implementation Clarifications

This document provides detailed answers to implementation questions for Phase III.

---

## MCP Server Questions

### 1. Should MCP server run as separate service or integrated with FastAPI?

**Answer: Integrated with FastAPI using Streamable HTTP transport.**

The MCP server should run as part of the FastAPI backend, not as a separate service. This simplifies deployment and allows direct access to the database session and existing task services.

```python
# backend/app/mcp/server.py
from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI

mcp = FastMCP("todo-mcp-server", json_response=True)

@mcp.tool()
async def add_task(user_id: str, title: str, description: str = None) -> dict:
    """Create a new task for the user."""
    # Implementation using existing task service
    pass

# Mount MCP server on FastAPI
def setup_mcp(app: FastAPI):
    app.mount("/mcp", mcp.get_app())
```

**Rationale:**
- Single deployment unit
- Shared database connections
- Reuse existing Phase 2 task services
- Simpler authentication flow

---

### 2. How should we handle MCP tool authentication with JWT?

**Answer: User ID is injected by the ChatService from the JWT, never passed by the AI.**

The MCP tools accept `user_id` as a parameter, but this is **never exposed to the AI agent**. Instead:

1. ChatService extracts `user_id` from the JWT token
2. Before executing any tool, ChatService injects the authenticated `user_id`
3. The AI only sees tools without the `user_id` parameter

```python
# Tool definition exposed to OpenAI (no user_id)
{
    "type": "function",
    "function": {
        "name": "add_task",
        "parameters": {
            "properties": {
                "title": {"type": "string"},
                "description": {"type": "string"}
            },
            "required": ["title"]
        }
    }
}

# Actual execution (user_id injected)
async def execute_tool_secure(tool_name: str, user_id: str, args: dict):
    args["user_id"] = user_id  # Injected from JWT
    return await mcp_server.call_tool(tool_name, args)
```

---

### 3. What's the expected tool response format?

**Answer: Consistent JSON format with success flag, data, and message.**

```python
# Success response
{
    "success": True,
    "task": {
        "id": "uuid-string",
        "title": "Task title",
        "description": "Optional description",
        "is_completed": False,
        "created_at": "2025-01-15T10:30:00Z"
    },
    "message": "Created task: Task title"
}

# Error response
{
    "success": False,
    "error": "Task not found"
}

# List response
{
    "success": True,
    "tasks": [...],
    "count": 5,
    "filter": "pending",
    "message": "Found 5 pending task(s)"
}
```

The `message` field is used by the AI to formulate natural language responses.

---

### 4. How to handle tool execution errors in MCP?

**Answer: Return structured errors that the AI can interpret and explain to users.**

```python
@mcp.tool()
async def delete_task(user_id: str, task_id: str) -> dict:
    try:
        task = await task_service.get(task_id)

        if not task:
            return {"success": False, "error": f"Task {task_id} not found"}

        if str(task.user_id) != user_id:
            return {"success": False, "error": "Access denied"}

        await task_service.delete(task_id)
        return {"success": True, "message": f"Deleted task: {task.title}"}

    except Exception as e:
        logger.error(f"Tool error: {e}")
        return {"success": False, "error": "An unexpected error occurred"}
```

The AI receives the error response and generates a user-friendly explanation.

---

## OpenAI Integration

### 5. OpenAI Agents SDK vs LangChain vs direct API calls?

**Answer: Use OpenAI Agents SDK for this project.**

| Approach | Pros | Cons | Recommendation |
|----------|------|------|----------------|
| **OpenAI Agents SDK** | Native OpenAI support, built-in MCP integration, lightweight, tracing included | OpenAI-specific | **USE THIS** |
| LangChain | Provider-agnostic, large ecosystem | Heavy dependency, more complex | Not needed |
| Direct API | Full control, minimal dependencies | Manual tool handling, no streaming helpers | Too low-level |

**Why Agents SDK:**
- Native MCP support via `MCPServerStreamableHttp`
- Built-in function calling and tool execution loop
- Automatic conversation history management
- Tracing for debugging
- Lightweight (single dependency)

```bash
pip install openai-agents
```

---

### 6. How to configure the agent for task management?

**Answer: Create a single Agent with MCP tools and specific instructions.**

```python
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

async def create_task_agent(mcp_url: str):
    async with MCPServerStreamableHttp(
        name="Todo MCP Server",
        params={"url": mcp_url},
        cache_tools_list=True,
    ) as mcp_server:

        agent = Agent(
            name="Todo Assistant",
            instructions=SYSTEM_PROMPT,
            mcp_servers=[mcp_server],
            model="gpt-4",  # or "gpt-3.5-turbo" for cost savings
        )

        return agent
```

---

### 7. What system prompt should we use for the agent?

**Answer: Clear, concise instructions focused on task management.**

```python
SYSTEM_PROMPT = """You are a helpful task management assistant. You help users manage their todo list through natural conversation.

## Your Capabilities
You can:
- Add new tasks (with optional descriptions)
- List tasks (all, pending, or completed)
- Update task titles and descriptions
- Mark tasks as complete or incomplete
- Delete tasks

## Guidelines
1. Be concise but friendly
2. Always confirm when you've completed an action
3. If a request is unclear, ask for clarification
4. When listing tasks, format them clearly with IDs
5. Confirm before deleting tasks if the user seems uncertain
6. If multiple tasks match a description, ask which one

## Response Style
- Keep responses short (1-3 sentences usually)
- Use the task title in confirmations
- Include task IDs when relevant for follow-up actions

## Examples
User: "Add a task to buy groceries"
You: "I've added 'buy groceries' to your tasks!"

User: "What's pending?"
You: "You have 3 pending tasks:
1. buy groceries
2. call mom
3. finish report"

User: "Complete task 1"
You: "Done! 'buy groceries' has been marked as complete."
"""
```

---

### 8. How to handle rate limiting and costs?

**Answer: Implement token limits, use appropriate models, and add retry logic.**

```python
# Configuration
AGENT_CONFIG = {
    "model": os.getenv("OPENAI_MODEL", "gpt-4"),  # Use gpt-3.5-turbo for lower costs
    "max_tokens": 500,  # Limit response length
}

MAX_CONVERSATION_MESSAGES = 20  # Limit context window

# Retry logic with exponential backoff
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10)
)
async def call_agent_with_retry(agent, message, context):
    return await Runner.run(agent, message, context=context)

# Cost estimation (approximate)
# GPT-4: ~$0.03/1K input, ~$0.06/1K output
# GPT-3.5-turbo: ~$0.0005/1K input, ~$0.0015/1K output
# Target: <$0.01 per conversation (use gpt-3.5-turbo for cost efficiency)
```

---

## ChatKit Configuration

### 9. OpenAI domain allowlist setup process?

**Answer: Required for production. Add domain in OpenAI Platform settings.**

**Steps:**
1. Go to [OpenAI Platform Domain Allowlist](https://platform.openai.com/settings/organization/security/domain-allowlist)
2. Add your production domain (e.g., `yourdomain.com`)
3. For development, `localhost` works without allowlist

**Important Notes:**
- ChatKit **will not render** if domain is not allowlisted
- No error message is shown - widget simply doesn't appear
- API key must be from the same organization as your workflow
- This is a security feature, not a bug

```javascript
// Development (no domain key needed)
const { control } = useChatKit({
  api: {
    async getClientSecret() {
      const res = await fetch('/api/chatkit/session', { method: 'POST' });
      return (await res.json()).client_secret;
    },
  },
});

// Production (domain verified automatically)
// Same code, but domain must be in allowlist
```

---

### 10. ChatKit customization options and limits?

**Answer: Extensive styling options, but limited component customization.**

**What you CAN customize:**
- CSS styling via className
- Message formatting
- Attachment handling
- Event callbacks
- Session management

**What you CANNOT change:**
- Core chat components
- Message bubble structure
- Internal streaming logic

```jsx
<ChatKit
  control={control}
  className="h-full w-full rounded-lg shadow-lg"
  // Custom event handlers
  onMessage={(msg) => console.log('New message:', msg)}
  onError={(err) => console.error('ChatKit error:', err)}
/>
```

**Alternative if more customization needed:**
Build custom chat UI using direct OpenAI API calls with streaming.

---

### 11. How to integrate with existing Next.js frontend?

**Answer: Install package, add script, create chat page.**

```bash
npm install @openai/chatkit-react
```

**1. Add script to `app/layout.tsx`:**
```tsx
import Script from 'next/script';

export default function RootLayout({ children }) {
  return (
    <html>
      <head>
        <Script
          src="https://cdn.platform.openai.com/deployments/chatkit/chatkit.js"
          strategy="beforeInteractive"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
```

**2. Create chat page `app/(protected)/chat/page.tsx`:**
```tsx
'use client';
import { ChatKit, useChatKit } from '@openai/chatkit-react';
import { useAuth } from '@/lib/auth-context';

export default function ChatPage() {
  const { token } = useAuth();

  const { control } = useChatKit({
    api: {
      async getClientSecret() {
        const res = await fetch('/api/chatkit/session', {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });
        const { client_secret } = await res.json();
        return client_secret;
      },
    },
  });

  return (
    <div className="h-screen p-4">
      <ChatKit control={control} className="h-full w-full" />
    </div>
  );
}
```

---

### 12. Message streaming implementation?

**Answer: ChatKit handles streaming automatically. For custom implementation:**

**Option A: ChatKit (Automatic)**
ChatKit handles all streaming internally. No additional code needed.

**Option B: Custom Implementation (if not using ChatKit)**
```python
# Backend: FastAPI SSE endpoint
from fastapi.responses import StreamingResponse
from agents import Runner

@router.post("/chat")
async def chat(request: ChatRequest, current_user: User = Depends(get_current_user)):
    async def generate():
        result = Runner.run_streamed(agent, request.message)
        async for chunk in result.stream_events():
            if chunk.type == "text_delta":
                yield f"data: {json.dumps({'content': chunk.data})}\n\n"
        yield f"data: {json.dumps({'done': True})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
```

```typescript
// Frontend: EventSource handling
const eventSource = new EventSource('/api/chat');
eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.done) {
    eventSource.close();
  } else {
    setMessage(prev => prev + data.content);
  }
};
```

---

## Database Design

### 13. Conversations table schema details?

**Answer: Simple schema with user association and metadata.**

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'::jsonb,

    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_updated ON conversations(updated_at DESC);
```

**SQLModel:**
```python
class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    metadata: str = Field(default="{}")  # JSON string for flexibility

    messages: List["Message"] = Relationship(back_populates="conversation")
```

---

### 14. Messages table schema and indexing?

**Answer: Store role, content, and tool interactions with proper indexing.**

```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'tool')),
    content TEXT,
    tool_calls JSONB,      -- [{name, arguments, id}]
    tool_results JSONB,    -- [{tool_call_id, output}]
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_conversation FOREIGN KEY (conversation_id)
        REFERENCES conversations(id) ON DELETE CASCADE
);

-- Primary index for loading conversation history
CREATE INDEX idx_messages_conversation_created
    ON messages(conversation_id, created_at);

-- For cleanup queries
CREATE INDEX idx_messages_created ON messages(created_at);
```

---

### 15. How to efficiently retrieve conversation history?

**Answer: Load last N messages with single query, ordered by time.**

```python
async def get_conversation_history(
    db: Session,
    conversation_id: UUID,
    limit: int = 20
) -> List[Message]:
    """Get recent messages for context building."""
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    results = db.exec(statement).all()
    return list(reversed(results))  # Oldest first for context

def build_openai_messages(messages: List[Message]) -> List[dict]:
    """Convert database messages to OpenAI format."""
    openai_messages = []
    for msg in messages:
        if msg.role == "user":
            openai_messages.append({"role": "user", "content": msg.content})
        elif msg.role == "assistant":
            assistant_msg = {"role": "assistant", "content": msg.content}
            if msg.tool_calls:
                assistant_msg["tool_calls"] = json.loads(msg.tool_calls)
            openai_messages.append(assistant_msg)
        elif msg.role == "tool":
            results = json.loads(msg.tool_results)
            for result in results:
                openai_messages.append({
                    "role": "tool",
                    "tool_call_id": result["tool_call_id"],
                    "content": json.dumps(result["output"])
                })
    return openai_messages
```

---

### 16. Conversation cleanup and retention policy?

**Answer: Implement soft limits and optional scheduled cleanup.**

```python
# Configuration
MAX_MESSAGES_PER_CONVERSATION = 100  # Hard limit
CONVERSATION_RETENTION_DAYS = 30     # Optional cleanup

# Soft limit: Prune old messages when saving new ones
async def save_message_with_pruning(
    db: Session,
    conversation_id: UUID,
    message: Message
):
    # Count existing messages
    count = db.exec(
        select(func.count(Message.id))
        .where(Message.conversation_id == conversation_id)
    ).one()

    # Prune oldest if over limit
    if count >= MAX_MESSAGES_PER_CONVERSATION:
        oldest = db.exec(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
            .limit(count - MAX_MESSAGES_PER_CONVERSATION + 1)
        ).all()
        for old_msg in oldest:
            db.delete(old_msg)

    db.add(message)
    db.commit()

# Optional: Scheduled cleanup job
async def cleanup_old_conversations():
    """Run daily via cron or scheduled task."""
    cutoff = datetime.utcnow() - timedelta(days=CONVERSATION_RETENTION_DAYS)
    db.exec(
        delete(Conversation)
        .where(Conversation.updated_at < cutoff)
    )
    db.commit()
```

---

## Natural Language Processing

### 17. How specific should the agent be in understanding commands?

**Answer: The OpenAI model handles NLU automatically. No custom training needed.**

The GPT-4/GPT-3.5-turbo models are pre-trained to understand:
- Various phrasings ("add", "create", "I need to remember")
- Context references ("that one", "the first task")
- Implicit intents ("I'm done with groceries" → complete task)

**The system prompt guides behavior, not a separate NLU system.**

```python
# The model understands all these naturally:
"Add a task to buy groceries"         # → add_task
"I need to remember to call mom"      # → add_task
"Show me what's pending"              # → list_tasks(status="pending")
"Mark the groceries as done"          # → list_tasks → complete_task
"Change task 1 to 'Call mom tonight'" # → update_task
```

---

### 18. Should we implement custom intent recognition?

**Answer: No. Let the AI model handle intent recognition via tool selection.**

The OpenAI model automatically:
1. Parses user intent from natural language
2. Selects appropriate tool(s)
3. Extracts parameters from the message
4. Handles ambiguity by asking clarifying questions

**Custom intent recognition would be redundant and less flexible.**

---

### 19. How to handle ambiguous commands?

**Answer: The AI asks for clarification. Configure via system prompt.**

```python
# Add to system prompt:
"""
## Handling Ambiguity
- If multiple tasks match a description, list them and ask which one
- If a command is unclear, ask for clarification before acting
- Confirm destructive actions (delete) if user seems uncertain

Example:
User: "Complete the groceries task"
[If multiple match]: "I found 2 tasks with 'groceries':
1. Buy groceries (task 3)
2. Grocery list (task 7)
Which one did you mean?"
"""
```

The AI model handles this automatically with proper prompting.

---

### 20. Multilingual support requirements?

**Answer: Not required for MVP. AI handles multiple languages automatically.**

GPT-4/GPT-3.5-turbo supports many languages out of the box:
- User can type in any language
- Model responds in the same language
- No additional configuration needed

**For MVP: English-focused, but works with other languages automatically.**

If strict multilingual support is needed later:
```python
# Add to system prompt:
"""
Respond in the same language the user writes in.
If the user switches languages, switch with them.
"""
```

---

## Deployment Questions

### 21. OpenAI API key security in production?

**Answer: Server-side only, never expose to client.**

```python
# Backend environment variable
OPENAI_API_KEY=sk-proj-...

# Load securely in config.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str = os.getenv("OPENAI_API_KEY")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
```

**Security checklist:**
- [ ] API key in environment variable, not code
- [ ] `.env` in `.gitignore`
- [ ] API key never sent to frontend
- [ ] Use project-scoped keys (not organization-wide)
- [ ] Set usage limits in OpenAI dashboard
- [ ] Monitor usage for anomalies

---

### 22. ChatKit deployment requirements?

**Answer: Domain allowlist + backend session endpoint + CDN script.**

**Requirements:**
1. **Domain allowlist**: Add production domain to OpenAI settings
2. **Backend endpoint**: `/api/chatkit/session` that creates sessions
3. **CDN script**: Loaded from OpenAI's CDN

```python
# Backend session endpoint
@router.post("/chatkit/session")
async def create_chatkit_session(
    current_user: User = Depends(get_current_user)
):
    """Create ChatKit session for authenticated user."""
    from openai import OpenAI
    client = OpenAI()

    session = client.chatkit.sessions.create(
        workflow_id=settings.chatkit_workflow_id,
        # Pass user context if needed
    )

    return {"client_secret": session.client_secret}
```

**Vercel deployment:**
- Set `OPENAI_API_KEY` in Vercel environment variables
- Set `CHATKIT_WORKFLOW_ID`
- Add Vercel domain to OpenAI allowlist

---

### 23. MCP server deployment considerations?

**Answer: Integrated with FastAPI, no separate deployment needed.**

Since MCP server is integrated with FastAPI:
- Deploys with the backend (Railway/Render/etc.)
- Single container/process
- Shared database connection
- Same authentication layer

**Docker configuration:**
```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**requirements.txt additions:**
```
openai-agents>=0.6.0
mcp>=1.25.0
```

---

### 24. Cost management for OpenAI API usage?

**Answer: Use GPT-3.5-turbo, limit context, monitor usage.**

**Cost optimization strategies:**

| Strategy | Savings | Implementation |
|----------|---------|----------------|
| Use GPT-3.5-turbo | ~95% | `model="gpt-3.5-turbo"` |
| Limit context | ~50% | `MAX_CONVERSATION_MESSAGES=20` |
| Limit response | ~30% | `max_tokens=500` |
| Cache tool results | ~20% | Cache list_tasks results |

**Estimated costs per conversation:**
- GPT-4: ~$0.05-0.10
- GPT-3.5-turbo: ~$0.001-0.005

**Monitoring:**
```python
# Log token usage
async def process_message_with_logging(agent, message, user_id):
    result = await Runner.run(agent, message)

    # Log usage (implement actual logging)
    logger.info(f"User: {user_id}, Tokens: {result.usage.total_tokens}")

    return result
```

**OpenAI Dashboard:**
- Set monthly budget limits
- Enable usage alerts
- Monitor per-project usage

---

## Summary Implementation Decisions

| Question | Decision |
|----------|----------|
| MCP Server | Integrated with FastAPI |
| Auth | JWT injection in ChatService |
| AI Framework | OpenAI Agents SDK |
| Frontend | OpenAI ChatKit |
| Model | GPT-3.5-turbo (cost), GPT-4 (quality) |
| Intent Recognition | Model-native (no custom) |
| Multilingual | Automatic (no config) |
| Context Limit | 20 messages |
| Retention | 30 days (optional) |

---

## References

- [OpenAI Agents SDK Documentation](https://openai.github.io/openai-agents-python/)
- [OpenAI Agents SDK GitHub](https://github.com/openai/openai-agents-python)
- [OpenAI Agents SDK Quickstart](https://openai.github.io/openai-agents-python/quickstart/)
- [MCP with OpenAI Agents](https://openai.github.io/openai-agents-python/mcp/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Python SDK Documentation](https://modelcontextprotocol.github.io/python-sdk/)
- [OpenAI ChatKit GitHub](https://github.com/openai/chatkit-js)
- [ChatKit React Package](https://www.npmjs.com/package/@openai/chatkit-react)
- [OpenAI Domain Allowlist](https://platform.openai.com/settings/organization/security/domain-allowlist)
- [ChatKit Domain Setup Guide](https://medium.com/@mcraddock/getting-started-with-openai-chatkit-the-one-setup-step-you-cant-skip-7d4c0110404a)
