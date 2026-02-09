# Phase III Implementation Plan: AI Chatbot

## Overview

This plan details the implementation of the AI-powered chatbot for todo management using OpenAI Agents SDK, MCP Server, and ChatKit.

**Timeline**: Days 15-21 (Week 3)
**Goal**: Natural language task management via chat interface

---

## Day 15: MCP Server Foundation

### Objectives
- Set up MCP SDK and create tool definitions
- Implement all five task operation tools
- Add input validation and error handling

### Tasks

#### 15.1 MCP SDK Setup
```bash
# Add to backend/requirements.txt
mcp>=1.25.0
```

**Files to create:**
- `backend/app/mcp/__init__.py`
- `backend/app/mcp/server.py`
- `backend/app/mcp/tools/__init__.py`

#### 15.2 Implement MCP Server Core
```python
# backend/app/mcp/server.py
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("todo-mcp-server", json_response=True)
```

#### 15.3 Implement Task Tools

| Tool | File | Priority |
|------|------|----------|
| `add_task` | `tools/add_task.py` | P0 |
| `list_tasks` | `tools/list_tasks.py` | P0 |
| `complete_task` | `tools/complete_task.py` | P0 |
| `update_task` | `tools/update_task.py` | P1 |
| `delete_task` | `tools/delete_task.py` | P1 |

#### 15.4 Tool Implementation Template
```python
# backend/app/mcp/tools/add_task.py
from ..server import mcp
from app.models.task import Task
from app.db.session import get_session

@mcp.tool()
async def add_task(user_id: str, title: str, description: str = None) -> dict:
    """Create a new task for the user.

    Args:
        user_id: The authenticated user's ID
        title: The title of the task (required, max 200 chars)
        description: Optional description (max 1000 chars)

    Returns:
        dict with success status and created task details
    """
    # Validation
    if not title or len(title.strip()) == 0:
        return {"success": False, "error": "Title cannot be empty"}

    if len(title) > 200:
        return {"success": False, "error": "Title must be 200 characters or less"}

    # Create task
    async with get_session() as session:
        task = Task(
            user_id=user_id,
            title=title.strip(),
            description=description.strip() if description else None
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)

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

### Day 15 Deliverables
- [ ] MCP SDK installed and configured
- [ ] `add_task` tool implemented and tested
- [ ] `list_tasks` tool implemented and tested
- [ ] `complete_task` tool implemented and tested
- [ ] `update_task` tool implemented and tested
- [ ] `delete_task` tool implemented and tested
- [ ] All tools return consistent response format

### Testing Checkpoint
```bash
# Test MCP server standalone
uv run --with mcp python -m app.mcp.server

# Use MCP Inspector to test tools
npx -y @modelcontextprotocol/inspector
# Connect to http://localhost:8000/mcp
```

---

## Day 16: MCP Integration with FastAPI

### Objectives
- Mount MCP server on FastAPI
- Implement secure user_id injection
- Create ChatService for tool orchestration

### Tasks

#### 16.1 Mount MCP on FastAPI
```python
# backend/app/main.py
from app.mcp.server import mcp

app = FastAPI(title="Todo API")

# Mount MCP server
app.mount("/mcp", mcp.get_app())
```

#### 16.2 Create ChatService
```python
# backend/app/services/chat_service.py
class ChatService:
    def __init__(self, db: Session, user_id: str):
        self.db = db
        self.user_id = user_id
        self.mcp_url = "http://localhost:8000/mcp"

    async def execute_tool(self, tool_name: str, args: dict) -> dict:
        """Execute MCP tool with authenticated user_id."""
        # Inject user_id (never from AI)
        args["user_id"] = self.user_id

        # Call MCP tool
        # Implementation depends on how we connect to MCP
        pass
```

#### 16.3 Database Schema Extensions

**Create migration for conversations and messages:**

```python
# backend/app/models/conversation.py
from sqlmodel import SQLModel, Field, Relationship
from uuid import UUID, uuid4
from datetime import datetime
from typing import Optional, List

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    metadata: Optional[str] = Field(default="{}")

    messages: List["Message"] = Relationship(back_populates="conversation")


class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", nullable=False)
    role: str = Field(max_length=20)  # user, assistant, tool
    content: Optional[str] = None
    tool_calls: Optional[str] = None   # JSON string
    tool_results: Optional[str] = None # JSON string
    created_at: datetime = Field(default_factory=datetime.utcnow)

    conversation: Conversation = Relationship(back_populates="messages")
```

#### 16.4 Create Chat API Endpoint
```python
# backend/app/api/v1/chat.py
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Main chat endpoint."""
    chat_service = ChatService(db, str(current_user.id))
    # Implementation in Day 17
    pass

@router.get("/history")
async def get_history(
    conversation_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get conversation history."""
    pass
```

### Day 16 Deliverables
- [ ] MCP server mounted on FastAPI at `/mcp`
- [ ] `conversations` table created
- [ ] `messages` table created
- [ ] ChatService class created with `execute_tool` method
- [ ] `/api/chat` endpoint stub created
- [ ] `/api/chat/history` endpoint stub created
- [ ] User ID injection tested and secure

### Testing Checkpoint
```bash
# Test MCP via FastAPI
curl -X POST http://localhost:8000/mcp/tools/list_tasks \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test-user-id", "status": "all"}'
```

---

## Day 17: OpenAI Agents SDK Setup

### Objectives
- Install and configure OpenAI Agents SDK
- Create task management agent with system prompt
- Connect agent to MCP tools

### Tasks

#### 17.1 Install Agents SDK
```bash
# Add to backend/requirements.txt
openai-agents>=0.6.0
```

#### 17.2 Configure Agent
```python
# backend/app/services/agent_config.py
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
"""

AGENT_CONFIG = {
    "model": "gpt-3.5-turbo",  # Use gpt-4 for better quality
    "temperature": 0.7,
    "max_tokens": 500,
}
```

#### 17.3 Create Agent with MCP
```python
# backend/app/services/chat_service.py
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

class ChatService:
    async def create_agent(self):
        """Create agent with MCP tools."""
        self.mcp_server = MCPServerStreamableHttp(
            name="Todo MCP Server",
            params={"url": f"{self.mcp_url}"},
            cache_tools_list=True,
        )

        await self.mcp_server.__aenter__()

        self.agent = Agent(
            name="Todo Assistant",
            instructions=SYSTEM_PROMPT,
            mcp_servers=[self.mcp_server],
            model=AGENT_CONFIG["model"],
        )

    async def process_message(self, message: str, conversation_id: Optional[str] = None):
        """Process user message and return response."""
        # Load or create conversation
        conversation = await self._get_or_create_conversation(conversation_id)

        # Load conversation history
        history = await self._load_history(conversation.id)

        # Build context
        context = self._build_context(history)

        # Run agent
        result = await Runner.run(
            self.agent,
            message,
            context=context
        )

        # Save messages
        await self._save_user_message(conversation.id, message)
        await self._save_assistant_message(conversation.id, result)

        return {
            "conversation_id": str(conversation.id),
            "content": result.final_output,
            "tool_calls": self._extract_tool_calls(result)
        }
```

#### 17.4 Implement Conversation Context
```python
# backend/app/services/chat_service.py
def _build_context(self, messages: List[Message]) -> dict:
    """Build conversation context for agent."""
    openai_messages = []

    for msg in messages:
        if msg.role == "user":
            openai_messages.append({
                "role": "user",
                "content": msg.content
            })
        elif msg.role == "assistant":
            assistant_msg = {"role": "assistant", "content": msg.content}
            if msg.tool_calls:
                assistant_msg["tool_calls"] = json.loads(msg.tool_calls)
            openai_messages.append(assistant_msg)

    return {"messages": openai_messages}
```

### Day 17 Deliverables
- [ ] OpenAI Agents SDK installed
- [ ] System prompt defined and tested
- [ ] Agent created with MCP connection
- [ ] `process_message` method implemented
- [ ] Conversation context building works
- [ ] Basic chat interaction tested

### Testing Checkpoint
```python
# Test agent directly
async def test_agent():
    service = ChatService(db, "test-user-id")
    await service.create_agent()

    response = await service.process_message("Add a task to buy groceries")
    print(response)

    response = await service.process_message("Show my tasks")
    print(response)
```

---

## Day 18: Agent Refinement

### Objectives
- Improve natural language handling
- Add streaming support
- Handle edge cases and errors

### Tasks

#### 18.1 Add Streaming Support
```python
# backend/app/services/chat_service.py
from agents import Runner

async def process_message_streamed(
    self,
    message: str,
    conversation_id: Optional[str] = None
) -> AsyncGenerator[str, None]:
    """Process message with streaming response."""
    conversation = await self._get_or_create_conversation(conversation_id)
    history = await self._load_history(conversation.id)
    context = self._build_context(history)

    # Save user message first
    await self._save_user_message(conversation.id, message)

    # Stream response
    result = Runner.run_streamed(self.agent, message, context=context)

    full_response = ""
    tool_calls = []

    async for event in result.stream_events():
        if event.type == "raw_response_event":
            if hasattr(event.data, 'delta') and event.data.delta.content:
                chunk = event.data.delta.content
                full_response += chunk
                yield json.dumps({"type": "content", "data": chunk}) + "\n"

        elif event.type == "tool_called":
            tool_calls.append({
                "name": event.data.name,
                "arguments": event.data.arguments
            })
            yield json.dumps({"type": "tool_call", "data": event.data.name}) + "\n"

    # Save assistant message
    await self._save_assistant_message(
        conversation.id,
        full_response,
        tool_calls
    )

    yield json.dumps({"type": "done", "conversation_id": str(conversation.id)}) + "\n"
```

#### 18.2 Update Chat Endpoint for Streaming
```python
# backend/app/api/v1/chat.py
@router.post("")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Main chat endpoint with streaming."""
    chat_service = ChatService(db, str(current_user.id))
    await chat_service.create_agent()

    return StreamingResponse(
        chat_service.process_message_streamed(
            request.message,
            request.conversation_id
        ),
        media_type="text/event-stream"
    )
```

#### 18.3 Add Error Handling
```python
# backend/app/services/chat_service.py
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10)
)
async def _call_agent_with_retry(self, message: str, context: dict):
    """Call agent with retry logic."""
    try:
        return await Runner.run(self.agent, message, context=context)
    except Exception as e:
        logger.error(f"Agent error: {e}")
        raise

async def process_message(self, message: str, conversation_id: Optional[str] = None):
    """Process with error handling."""
    try:
        # ... existing logic ...
        result = await self._call_agent_with_retry(message, context)
        return result
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return {
            "error": True,
            "content": "I'm having trouble processing your request. Please try again."
        }
```

#### 18.4 Test Complex Scenarios

| Scenario | Test Input | Expected Behavior |
|----------|------------|-------------------|
| Create task | "Add buy groceries" | Creates task, confirms |
| List pending | "What's pending?" | Lists incomplete tasks |
| Complete task | "Mark task 1 as done" | Completes task, confirms |
| Ambiguous | "Complete the groceries" | Lists matching, asks which |
| Delete confirm | "Delete task 2" | Deletes, confirms |
| Multi-turn | "Add task" → "Buy milk" | Creates "Buy milk" |
| Error | "Complete task 999" | Returns "not found" message |

### Day 18 Deliverables
- [ ] Streaming response implemented
- [ ] Chat endpoint returns SSE stream
- [ ] Error handling with retries
- [ ] Ambiguous command handling tested
- [ ] Multi-turn conversations working
- [ ] All test scenarios passing

### Testing Checkpoint
```bash
# Test streaming endpoint
curl -X POST http://localhost:8000/api/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to buy groceries"}' \
  --no-buffer
```

---

## Day 19: ChatKit Frontend Integration

### Objectives
- Install and configure ChatKit
- Set up domain allowlist
- Create chat page with ChatKit components

### Tasks

#### 19.1 Install ChatKit
```bash
cd frontend
npm install @openai/chatkit-react
```

#### 19.2 Add ChatKit Script to Layout
```tsx
// frontend/app/layout.tsx
import Script from 'next/script';

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <Script
          src="https://cdn.platform.openai.com/deployments/chatkit/chatkit.js"
          strategy="beforeInteractive"
        />
      </head>
      <body className={inter.className}>
        {children}
      </body>
    </html>
  );
}
```

#### 19.3 Create Chat Page
```tsx
// frontend/app/(protected)/chat/page.tsx
'use client';

import { ChatKit, useChatKit } from '@openai/chatkit-react';
import { useAuth } from '@/lib/auth-context';

export default function ChatPage() {
  const { token } = useAuth();

  const { control } = useChatKit({
    api: {
      async getClientSecret(existing) {
        if (existing) {
          // Refresh logic if needed
        }

        const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/chatkit/session`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });

        if (!res.ok) {
          throw new Error('Failed to create session');
        }

        const { client_secret } = await res.json();
        return client_secret;
      },
    },
  });

  return (
    <div className="h-screen flex flex-col">
      <header className="bg-white border-b p-4">
        <h1 className="text-xl font-semibold">Task Assistant</h1>
        <p className="text-gray-500 text-sm">Manage your tasks with natural language</p>
      </header>

      <div className="flex-1 overflow-hidden">
        <ChatKit
          control={control}
          className="h-full w-full"
        />
      </div>
    </div>
  );
}
```

#### 19.4 Create Backend Session Endpoint
```python
# backend/app/api/v1/chatkit.py
from fastapi import APIRouter, Depends
from openai import OpenAI

router = APIRouter(prefix="/chatkit", tags=["chatkit"])

@router.post("/session")
async def create_session(
    current_user: User = Depends(get_current_user)
):
    """Create ChatKit session for authenticated user."""
    client = OpenAI(api_key=settings.openai_api_key)

    # Create session with workflow
    session = client.chatkit.sessions.create(
        workflow_id=settings.chatkit_workflow_id,
        metadata={
            "user_id": str(current_user.id)
        }
    )

    return {"client_secret": session.client_secret}
```

#### 19.5 Configure Domain Allowlist

**For Production:**
1. Go to https://platform.openai.com/settings/organization/security/domain-allowlist
2. Add your production domain (e.g., `todo-app.vercel.app`)
3. Save changes

**For Development:**
- `localhost` works without allowlist configuration

### Day 19 Deliverables
- [ ] ChatKit React package installed
- [ ] ChatKit script added to layout
- [ ] Chat page created at `/chat`
- [ ] Backend session endpoint working
- [ ] Domain allowlist configured (if deploying)
- [ ] Basic chat UI rendering

### Testing Checkpoint
```bash
# Start frontend
cd frontend && npm run dev

# Navigate to http://localhost:3000/chat
# Should see ChatKit interface
# Type "Add a task to test" and verify response
```

---

## Day 20: UI Polish and Testing

### Objectives
- Add navigation to chat
- Implement custom styling
- End-to-end testing

### Tasks

#### 20.1 Add Chat to Navigation
```tsx
// frontend/components/layout/Navigation.tsx
export function Navigation() {
  return (
    <nav className="bg-white border-b">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex justify-between h-16">
          <div className="flex space-x-8">
            <Link href="/tasks" className="...">Tasks</Link>
            <Link href="/chat" className="...">Chat Assistant</Link>
          </div>
          {/* User menu */}
        </div>
      </div>
    </nav>
  );
}
```

#### 20.2 Custom Chat Styling
```css
/* frontend/app/(protected)/chat/chat.css */
.chatkit-container {
  --chatkit-bg: #ffffff;
  --chatkit-user-bg: #3b82f6;
  --chatkit-assistant-bg: #f3f4f6;
  --chatkit-border-radius: 12px;
}

/* Custom message styling */
.chatkit-message-user {
  background: var(--chatkit-user-bg);
  color: white;
  border-radius: var(--chatkit-border-radius);
}

.chatkit-message-assistant {
  background: var(--chatkit-assistant-bg);
  border-radius: var(--chatkit-border-radius);
}
```

#### 20.3 Add Loading States
```tsx
// frontend/app/(protected)/chat/page.tsx
export default function ChatPage() {
  const { token, isLoading: authLoading } = useAuth();
  const [chatError, setChatError] = useState<string | null>(null);

  const { control, isReady } = useChatKit({
    api: {
      async getClientSecret(existing) {
        try {
          // ... existing logic ...
        } catch (error) {
          setChatError('Failed to connect to chat service');
          throw error;
        }
      },
    },
  });

  if (authLoading) {
    return <LoadingSpinner />;
  }

  if (chatError) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <p className="text-red-500">{chatError}</p>
          <button onClick={() => window.location.reload()}>
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col">
      {!isReady && <LoadingOverlay message="Connecting to assistant..." />}
      <ChatKit control={control} className="h-full w-full" />
    </div>
  );
}
```

#### 20.4 End-to-End Test Scenarios

| Test | Steps | Expected Result |
|------|-------|-----------------|
| Login → Chat | 1. Login 2. Navigate to /chat 3. Send message | Chat responds |
| Create via Chat | 1. "Add buy groceries" 2. Go to /tasks | Task appears in list |
| List via Chat | 1. Create tasks in /tasks 2. "Show my tasks" in chat | Lists all tasks |
| Complete via Chat | 1. "Mark task 1 done" 2. Check /tasks | Task marked complete |
| Persistence | 1. Send message 2. Refresh page | History preserved |
| Logout → Login | 1. Chat 2. Logout 3. Login | New conversation |

#### 20.5 Performance Testing
```bash
# Test response times
time curl -X POST http://localhost:8000/api/chat \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"message": "Show my tasks"}'

# Target: <3 seconds for 95% of requests
```

### Day 20 Deliverables
- [ ] Chat accessible from navigation
- [ ] Custom styling applied
- [ ] Loading states implemented
- [ ] Error handling in UI
- [ ] All E2E test scenarios passing
- [ ] Response times within target

---

## Day 21: Deployment & Submission

### Objectives
- Deploy backend with MCP and chat support
- Deploy frontend with ChatKit
- Create demo video
- Submit deliverables

### Tasks

#### 21.1 Backend Deployment (Railway/Render)

**Environment Variables:**
```bash
DATABASE_URL=postgresql://...
JWT_SECRET=...
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-3.5-turbo
CHATKIT_WORKFLOW_ID=wf_...
MAX_CONVERSATION_MESSAGES=20
```

**Deploy:**
```bash
# If using Railway
railway up

# If using Render
git push render main
```

#### 21.2 Frontend Deployment (Vercel)

**Environment Variables:**
```bash
NEXT_PUBLIC_API_URL=https://your-backend.railway.app
```

**Domain Allowlist:**
1. Add `your-app.vercel.app` to OpenAI domain allowlist
2. Verify ChatKit loads correctly

**Deploy:**
```bash
vercel --prod
```

#### 21.3 Verification Checklist

| Feature | Test | Status |
|---------|------|--------|
| Auth | Login/Signup works | [ ] |
| Tasks UI | CRUD operations work | [ ] |
| Chat | Messages send/receive | [ ] |
| MCP Tools | All 5 tools work via chat | [ ] |
| Streaming | Responses stream | [ ] |
| Persistence | Conversation history loads | [ ] |
| Mobile | Responsive on phone | [ ] |

#### 21.4 Demo Video Script

**Duration**: 2-3 minutes

1. **Intro** (15s)
   - "This is Phase 3: AI Chatbot for the Todo Evolution project"
   - Show deployed URL

2. **Authentication** (15s)
   - Login to the application
   - Show existing tasks

3. **Chat Interface** (30s)
   - Navigate to /chat
   - Show chat UI

4. **Task Creation** (30s)
   - "Add a task to buy groceries"
   - "I need to remember to call mom"
   - Show tasks created

5. **Task Queries** (30s)
   - "Show me all my tasks"
   - "What's pending?"
   - "What have I completed?"

6. **Task Management** (30s)
   - "Mark task 1 as complete"
   - "Change task 2 to 'Call mom tonight'"
   - "Delete task 3"

7. **Conversation Context** (15s)
   - Refresh page
   - Show history preserved
   - "What were we talking about?"

8. **Outro** (15s)
   - Summarize capabilities
   - Mention next phase (Kubernetes)

#### 21.5 Submission Checklist

- [ ] Backend deployed and accessible
- [ ] Frontend deployed and accessible
- [ ] All 5 MCP tools working
- [ ] Chat interface functional
- [ ] Conversation persistence working
- [ ] Demo video recorded
- [ ] README updated with Phase 3 info
- [ ] Git tagged as `phase-3-complete`

### Day 21 Deliverables
- [ ] Production deployment complete
- [ ] Domain allowlist configured
- [ ] Demo video recorded
- [ ] All features verified
- [ ] Documentation updated
- [ ] Phase 3 submitted

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| ChatKit domain issues | Test locally first, add domain early |
| OpenAI rate limits | Use gpt-3.5-turbo, implement retries |
| MCP connection failures | Add fallback error messages |
| Streaming issues | Have non-streaming fallback |
| Cost overruns | Set OpenAI usage limits |

---

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Response time | <3s (p95) | Backend logs |
| Tool success rate | >95% | Error logs |
| Chat availability | >99% | Uptime monitoring |
| User satisfaction | Functional demo | Video demonstration |

---

## Dependencies

### External Services
- OpenAI API (Agents SDK + ChatKit)
- Neon PostgreSQL
- Vercel (Frontend)
- Railway/Render (Backend)

### Python Packages
```
openai-agents>=0.6.0
mcp>=1.25.0
tenacity>=8.0.0
```

### NPM Packages
```
@openai/chatkit-react
```

---

## Post-Phase 3

After completion, prepare for **Phase 4: Kubernetes Deployment**:
- Dockerize backend and frontend
- Create Kubernetes manifests
- Set up local Minikube cluster
