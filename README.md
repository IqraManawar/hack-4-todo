# Evolution of Todo - Hackathon II

A spec-driven development project transforming a simple console todo app into a cloud-native AI-powered distributed system.

## Project Overview

This project demonstrates AI-native, spec-driven development using Claude Code and Spec-Kit Plus. All implementation is generated from specifications - no manual coding.

## 5-Phase Evolution

| Phase | Name | Description | Status |
|-------|------|-------------|--------|
| 1 | Console App | In-memory Python CLI todo application | ✅ Completed |
| 2 | Web App | FastAPI + Next.js full-stack application | ✅ Completed |
| 3 | AI Chatbot | OpenAI + natural language task management | **Current** |
| 4 | Kubernetes | Local Minikube deployment | Not Started |
| 5 | Cloud-Native | DigitalOcean K8s + event-driven patterns | Not Started |

## Features

### Phase 2 - Web Application
- **User Authentication**: Secure signup/login with JWT tokens and bcrypt password hashing
- **Task Management**: Full CRUD operations for tasks with title, description, and completion status
- **User Isolation**: Each user's tasks are private and secure
- **Responsive Design**: Mobile-first UI that works on all screen sizes
- **Real-time Updates**: Optimistic UI updates for instant feedback
- **Form Validation**: Client and server-side validation
- **Toast Notifications**: User feedback for all actions
- **Error Handling**: Graceful error recovery with error boundaries
- **Accessibility**: ARIA labels, keyboard navigation, and focus management

### Phase 3 - AI Chatbot (NEW!)
- **Natural Language Interface**: Manage tasks through conversational AI
- **OpenAI Integration**: Powered by GPT-4o-mini for intelligent task understanding
- **Function Calling**: AI directly executes task operations (add, list, update, delete, complete)
- **Conversation Persistence**: Chat history saved to database across sessions
- **Contextual Understanding**: AI maintains conversation context for multi-turn interactions
- **Real-time Chat**: Interactive chat interface with streaming support
- **Error Handling**: Graceful handling of API errors and rate limits

## Quick Start (Phase 2)

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (for local development)
- Neon PostgreSQL account (for production)

### Local Development with Docker

```bash
# Clone the repository
git clone <repository-url>
cd todo-app

# Start all services
docker compose up

# Access the application:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### Manual Development Setup

#### Backend (FastAPI)

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (from project root)
cp ../.env.example .env
# Edit .env with your settings (defaults work for local dev)

# Run the server
uvicorn app.main:app --reload
```

#### Frontend (Next.js)

```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run the development server
npm run dev
```

### Usage

1. Visit http://localhost:3000
2. Create an account or log in
3. Start managing your tasks!

### Phase 3: AI Chat Setup

To use the AI chat assistant, you need to configure an OpenAI API key:

1. Get an OpenAI API key from [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Add it to your `.env` file:
   ```bash
   OPENAI_API_KEY=sk-proj-your-key-here
   OPENAI_MODEL=gpt-4o-mini  # or gpt-4o for better quality
   ```
3. Restart the backend server
4. Navigate to http://localhost:3000/chat
5. Start chatting with your AI task assistant!

**Example Commands:**
- "Add a task to buy groceries"
- "Show me all my tasks"
- "What tasks are pending?"
- "Mark task [id] as complete"
- "Delete the meeting task"
- "Change task [id] to 'Call mom tonight'"

**Note:** The chat feature requires a valid OpenAI API key with available quota. If you see rate limit errors, check your API usage at [https://platform.openai.com/usage](https://platform.openai.com/usage).

## Project Structure

```
.
├── README.md                 # This file
├── CLAUDE.md                 # Claude Code instructions
├── CONSTITUTION.md           # Project principles
├── docker-compose.yml        # Local development setup
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── main.py          # FastAPI entry point
│   │   ├── config.py        # Settings (with OpenAI config)
│   │   ├── api/             # API routes
│   │   │   └── v1/
│   │   │       ├── auth.py  # Authentication endpoints
│   │   │       ├── tasks.py # Task endpoints
│   │   │       └── chat.py  # AI chat endpoints (Phase 3)
│   │   ├── core/            # Security utilities
│   │   ├── db/              # Database session
│   │   ├── models/          # SQLModel models
│   │   │   ├── user.py
│   │   │   ├── task.py
│   │   │   ├── conversation.py  # Phase 3
│   │   │   └── message.py       # Phase 3
│   │   ├── schemas/         # Pydantic schemas
│   │   │   └── chat.py      # Chat schemas (Phase 3)
│   │   ├── services/        # Business logic (Phase 3)
│   │   │   └── chat_service.py  # OpenAI integration
│   │   └── mcp/             # MCP tools (Phase 3)
│   │       └── tools/       # Task management tools
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # Next.js application
│   ├── app/                 # App Router pages
│   │   ├── (auth)/          # Login/Signup
│   │   └── (protected)/     # Protected routes
│   │       ├── tasks/       # Task management UI
│   │       └── chat/        # AI chat interface (Phase 3)
│   ├── components/          # React components
│   │   ├── chat/            # Chat UI components (Phase 3)
│   │   ├── tasks/           # Task components
│   │   └── ui/              # Reusable UI
│   ├── hooks/               # Custom hooks
│   ├── lib/                 # Utilities
│   ├── types/               # TypeScript types
│   └── Dockerfile
└── specs/                    # Specifications
    ├── phase-1-console/
    ├── phase-2-web/
    ├── phase-3-ai-chatbot/
    ├── phase-4-kubernetes/
    └── phase-5-cloud-native/
```

## Technology Stack

### Phase 2: Web Application

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Backend | FastAPI, SQLModel, Python 3.11+ |
| Database | PostgreSQL (Neon serverless) / SQLite (local) |
| Auth | JWT with bcrypt password hashing |
| Deployment | Vercel (frontend), Railway (backend) |

### Phase 3: AI Chatbot (Current)

| Component | Technology |
|-----------|------------|
| AI Provider | OpenAI GPT-4o-mini (gpt-4o for better quality) |
| Integration | OpenAI Function Calling API |
| Tools | 5 MCP-style task management tools |
| Database | Conversations and Messages tables |
| Features | Natural language understanding, conversation persistence |

### API Endpoints

#### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/signup | Register new user |
| POST | /api/auth/login | Login and get JWT |
| GET | /api/auth/me | Get current user |

#### Tasks
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/tasks | List user's tasks |
| POST | /api/tasks | Create task |
| GET | /api/tasks/{id} | Get task |
| PUT | /api/tasks/{id} | Update task |
| DELETE | /api/tasks/{id} | Delete task |
| PATCH | /api/tasks/{id}/complete | Toggle completion |

#### AI Chat (Phase 3)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/chat | Send message to AI assistant |
| POST | /api/chat/stream | Send message with streaming response |
| GET | /api/chat/history | Get conversation history |
| DELETE | /api/chat/history | Clear conversation history |

**MCP Tools Available to AI:**
- `add_task(title, description)` - Create new tasks
- `list_tasks(status)` - List all, pending, or completed tasks
- `update_task(task_id, title, description)` - Modify existing tasks
- `delete_task(task_id)` - Remove tasks
- `complete_task(task_id, is_completed)` - Toggle task completion

## Deployment

### Frontend (Vercel)

1. Import repository to Vercel
2. Set root directory to `frontend/`
3. Add environment variable:
   - `NEXT_PUBLIC_API_URL`: Your backend URL

### Backend (Railway)

1. Create new project in Railway
2. Connect GitHub repository
3. Set root directory to `backend/`
4. Add environment variables:
   - `DATABASE_URL`: Neon PostgreSQL connection string
   - `JWT_SECRET`: Secure random string
   - `FRONTEND_URL`: Your Vercel frontend URL

### Database (Neon)

1. Create account at neon.tech
2. Create new project
3. Copy connection string for Railway

## Development Principles

1. **Spec-First**: Write specifications before any implementation
2. **AI-Generated**: All code produced by Claude Code from specs
3. **Progressive**: Each phase builds on the previous
4. **Production-Ready**: Cloud-native best practices throughout

## Specifications

All specifications are in the `/specs` directory. Each phase has:

- `overview.md` - Phase objectives and goals
- `requirements.md` - Functional and non-functional requirements
- `architecture.md` - System design and structure
- `data-models.md` - Data structures and schemas
- `acceptance.md` - Acceptance criteria checklist
- `PLAN.md` - Implementation plan
- `TASKS.md` - Task tracking

## License

MIT
