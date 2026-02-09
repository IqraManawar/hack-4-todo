# Phase 3: AI Chatbot - Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js + ChatKit)                      │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                      OpenAI ChatKit Components                      │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌────────────────────────┐   │ │
│  │  │  <Thread />  │  │ <Composer /> │  │  <AssistantMessage />  │   │ │
│  │  │  Message     │  │  Input       │  │  Streaming Response    │   │ │
│  │  │  History     │  │  Handler     │  │  Tool Results          │   │ │
│  │  └──────────────┘  └──────────────┘  └────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                   │                                      │
│                           useChat hook (SWR)                            │
└───────────────────────────────────┼─────────────────────────────────────┘
                                    │ HTTP POST /api/chat
                                    │ (Streaming SSE)
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         Backend (FastAPI)                                │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                    Chat Router (/api/chat)                          │ │
│  │  POST /chat          GET /chat/history       DELETE /chat/history   │ │
│  └────────────────────────────────┬───────────────────────────────────┘ │
│                                   │                                      │
│  ┌────────────────────────────────┼───────────────────────────────────┐ │
│  │                         ChatService                                 │ │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌────────────────────┐ │ │
│  │  │ processMessage  │  │ buildContext    │  │ streamResponse     │ │ │
│  │  │ (stateless)     │  │ (from DB)       │  │ (SSE)              │ │ │
│  │  └─────────────────┘  └─────────────────┘  └────────────────────┘ │ │
│  └────────────────────────────────┬───────────────────────────────────┘ │
│                                   │                                      │
│  ┌────────────────────────────────┼───────────────────────────────────┐ │
│  │                    OpenAI Agents SDK                                │ │
│  │  ┌─────────────────────────────────────────────────────────────┐   │ │
│  │  │                     Agent Runner                             │   │ │
│  │  │  - System prompt with tool definitions                       │   │ │
│  │  │  - Conversation history from database                        │   │ │
│  │  │  - Tool execution via MCP                                    │   │ │
│  │  │  - Streaming response generation                             │   │ │
│  │  └─────────────────────────────────────────────────────────────┘   │ │
│  └────────────────────────────────┬───────────────────────────────────┘ │
│                                   │                                      │
│  ┌────────────────────────────────┼───────────────────────────────────┐ │
│  │                    MCP Server (Official SDK)                        │ │
│  │  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐          │ │
│  │  │ add_task  │ │list_tasks │ │update_task│ │delete_task│          │ │
│  │  └─────┬─────┘ └─────┬─────┘ └─────┬─────┘ └─────┬─────┘          │ │
│  │        │             │             │             │                  │ │
│  │  ┌─────┴─────────────┴─────────────┴─────────────┴──────┐          │ │
│  │  │              complete_task                            │          │ │
│  │  └───────────────────────────────────────────────────────┘          │ │
│  └────────────────────────────────┬───────────────────────────────────┘ │
│                                   │                                      │
│  ┌────────────────────────────────┴───────────────────────────────────┐ │
│  │                    Task Services (Phase 2)                          │ │
│  │  TaskCRUD          Database Session          Models                 │ │
│  └────────────────────────────────────────────────────────────────────┘ │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    Neon PostgreSQL Database                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │   users    │  │   tasks    │  │conversations│  │  messages  │        │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘        │
└─────────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app (extended)
│   │   ├── config.py                  # Settings (+ OPENAI_API_KEY)
│   │   ├── api/
│   │   │   ├── deps.py                # Dependencies
│   │   │   └── v1/
│   │   │       ├── auth.py            # Auth endpoints (Phase 2)
│   │   │       ├── tasks.py           # Task endpoints (Phase 2)
│   │   │       └── chat.py            # NEW: Chat endpoints
│   │   ├── core/
│   │   │   └── security.py            # JWT, bcrypt (Phase 2)
│   │   ├── db/
│   │   │   └── session.py             # SQLModel engine
│   │   ├── models/
│   │   │   ├── user.py                # User model (Phase 2)
│   │   │   ├── task.py                # Task model (Phase 2)
│   │   │   ├── conversation.py        # NEW: Conversation model
│   │   │   └── message.py             # NEW: Message model
│   │   ├── schemas/
│   │   │   ├── auth.py                # Auth schemas (Phase 2)
│   │   │   ├── task.py                # Task schemas (Phase 2)
│   │   │   └── chat.py                # NEW: Chat schemas
│   │   ├── services/
│   │   │   └── chat_service.py        # NEW: Chat orchestration
│   │   └── mcp/                       # NEW: MCP module
│   │       ├── __init__.py
│   │       ├── server.py              # MCP server setup
│   │       └── tools/
│   │           ├── __init__.py
│   │           ├── add_task.py
│   │           ├── list_tasks.py
│   │           ├── update_task.py
│   │           ├── delete_task.py
│   │           └── complete_task.py
│   └── requirements.txt               # + openai, mcp
│
├── frontend/
│   ├── app/
│   │   ├── (protected)/
│   │   │   ├── tasks/                 # Task UI (Phase 2)
│   │   │   └── chat/                  # NEW: Chat page
│   │   │       └── page.tsx
│   │   └── ...
│   ├── components/
│   │   ├── ui/                        # UI components (Phase 2)
│   │   └── chat/                      # NEW: Chat components
│   │       ├── ChatContainer.tsx      # Main chat wrapper
│   │       ├── ChatThread.tsx         # Message history
│   │       ├── ChatComposer.tsx       # Input field
│   │       └── TaskCard.tsx           # Task display in chat
│   ├── hooks/
│   │   └── useChat.ts                 # NEW: Chat state hook
│   └── lib/
│       └── chat-api.ts                # NEW: Chat API client
│
└── specs/
    └── phase-3-ai-chatbot/
        ├── overview.md
        ├── requirements.md
        ├── architecture.md
        ├── mcp-tools.md
        └── acceptance.md
```

## Component Details

### Backend Components

#### ChatService (`services/chat_service.py`)
```python
class ChatService:
    def __init__(self, db: Session, openai_client: OpenAI):
        self.db = db
        self.client = openai_client
        self.mcp_server = MCPServer()

    async def process_message(
        self,
        user_id: str,
        message: str,
        conversation_id: Optional[str]
    ) -> AsyncGenerator[str, None]:
        """
        Process user message and stream response.
        1. Load/create conversation from database
        2. Build context from conversation history
        3. Call OpenAI with tools
        4. Execute any tool calls via MCP
        5. Stream response back
        6. Save messages to database
        """
        pass

    def _build_messages(self, conversation: Conversation) -> List[dict]:
        """Build OpenAI messages from conversation history"""
        pass

    async def _execute_tool(self, tool_name: str, args: dict) -> dict:
        """Execute MCP tool and return result"""
        pass
```

#### MCP Server (`mcp/server.py`)
```python
from mcp import Server
from mcp.types import Tool, TextContent

class TaskMCPServer:
    def __init__(self):
        self.server = Server("todo-mcp-server")
        self._register_tools()

    def _register_tools(self):
        @self.server.tool("add_task")
        async def add_task(user_id: str, title: str, description: str = None):
            # Implementation using Phase 2 TaskCRUD
            pass

        @self.server.tool("list_tasks")
        async def list_tasks(user_id: str, status: str = "all"):
            pass

        # ... other tools

    def get_tool_definitions(self) -> List[dict]:
        """Return OpenAI-compatible tool definitions"""
        pass
```

#### Chat Router (`api/v1/chat.py`)
```python
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
) -> StreamingResponse:
    """
    Main chat endpoint with streaming response.
    """
    return StreamingResponse(
        chat_service.process_message(
            user_id=str(current_user.id),
            message=request.message,
            conversation_id=request.conversation_id
        ),
        media_type="text/event-stream"
    )

@router.get("/history")
async def get_history(
    conversation_id: Optional[str] = None,
    current_user: User = Depends(get_current_user)
) -> ChatHistoryResponse:
    """Get conversation history for user"""
    pass
```

### Frontend Components

#### ChatContainer (`components/chat/ChatContainer.tsx`)
```typescript
import { Thread, Composer, AssistantMessage } from '@openai/chatkit';

export function ChatContainer() {
  const { messages, sendMessage, isLoading } = useChat();

  return (
    <div className="flex flex-col h-full">
      <Thread messages={messages}>
        {messages.map((msg) => (
          msg.role === 'assistant'
            ? <AssistantMessage key={msg.id} message={msg} />
            : <UserMessage key={msg.id} message={msg} />
        ))}
      </Thread>
      <Composer
        onSend={sendMessage}
        disabled={isLoading}
        placeholder="Ask me to manage your tasks..."
      />
    </div>
  );
}
```

#### useChat Hook (`hooks/useChat.ts`)
```typescript
export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async (content: string) => {
    setIsLoading(true);
    // Add user message to state
    // Stream response from /api/chat
    // Update messages as chunks arrive
    setIsLoading(false);
  };

  const loadHistory = async () => {
    // Load conversation history from /api/chat/history
  };

  return { messages, sendMessage, isLoading, loadHistory };
}
```

## Database Schema

### conversations Table
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_conversations_user ON conversations(user_id);
```

### messages Table
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'tool')),
    content TEXT,
    tool_calls JSONB,        -- Array of tool calls made
    tool_results JSONB,      -- Results from tool execution
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation ON messages(conversation_id);
CREATE INDEX idx_messages_created ON messages(created_at);
```

### SQLModel Models

```python
# models/conversation.py
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List
import json

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    metadata: str = Field(default="{}")  # JSON string

    messages: List["Message"] = Relationship(back_populates="conversation")

# models/message.py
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

## Request/Response Flow

### Chat Message Flow

```
1. User types message in ChatKit Composer
   └─> "Add a task to buy groceries"

2. Frontend sends POST /api/chat
   └─> { message: "Add a task...", conversation_id: null }

3. Backend ChatService:
   a. Creates new conversation (or loads existing)
   b. Loads last N messages from database
   c. Builds OpenAI messages array with system prompt

4. OpenAI Agents SDK processes:
   a. Receives message + conversation context
   b. Decides to use add_task tool
   c. Returns tool_use response

5. MCP Server executes add_task:
   a. Validates user_id
   b. Creates task in database
   c. Returns success result

6. OpenAI receives tool result:
   a. Generates natural language response
   b. "I've added 'buy groceries' to your tasks!"

7. Backend streams response:
   a. Saves user message to database
   b. Saves assistant message to database
   c. Streams content via SSE

8. Frontend updates UI:
   a. Displays streamed response
   b. Updates message history
```

## Configuration

### Environment Variables

```bash
# Backend (.env)
DATABASE_URL=postgresql://...
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=1
FRONTEND_URL=http://localhost:3000

# Phase 3 additions
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4        # or gpt-3.5-turbo
MAX_CONVERSATION_MESSAGES=20  # Token limit management
```

### OpenAI Agent Configuration

```python
SYSTEM_PROMPT = """
You are a helpful task management assistant. You help users manage their
todo list through natural conversation.

Your capabilities:
- Add new tasks
- List tasks (all, pending, or completed)
- Update task titles and descriptions
- Mark tasks as complete
- Delete tasks

Guidelines:
- Be concise but friendly
- Always confirm when you've completed an action
- If a request is unclear, ask for clarification
- When listing tasks, format them clearly
- Confirm before deleting tasks
"""

AGENT_CONFIG = {
    "model": os.getenv("OPENAI_MODEL", "gpt-4"),
    "temperature": 0.7,
    "max_tokens": 500,
    "tools": mcp_server.get_tool_definitions()
}
```

## Error Handling

| Error | Handling Strategy |
|-------|-------------------|
| OpenAI API error | Retry 3x with exponential backoff, then error message |
| Tool execution failure | Return error to OpenAI, let it explain to user |
| Invalid task reference | Ask user to clarify which task |
| Unauthorized access | Return 401, redirect to login |
| Rate limit exceeded | Queue request, inform user of delay |
| Database error | Log error, return generic error message |

## Security Considerations

1. **Authentication**: All chat endpoints require valid JWT
2. **User Isolation**: Conversations/messages scoped to user_id
3. **Tool Security**: MCP tools validate user ownership
4. **Input Sanitization**: Sanitize user messages before processing
5. **API Key Security**: OpenAI key stored in environment, never exposed
