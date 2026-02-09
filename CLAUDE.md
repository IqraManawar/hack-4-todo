# Claude Code Instructions

## Project Overview

This is the "Evolution of Todo" hackathon project - a spec-driven development project transforming a simple console app into a cloud-native AI-powered distributed system.

## Current Phase: Phase 3 - AI Chatbot

### Objective
Add AI-powered natural language task management using OpenAI's GPT models with function calling to enable conversational task management.

### Technology Stack
- **Backend**: FastAPI, SQLModel, Python 3.11+, OpenAI SDK
- **Frontend**: Next.js 14, TypeScript, Tailwind CSS
- **Database**: PostgreSQL (Neon serverless) / SQLite (local dev)
- **Auth**: JWT tokens with bcrypt password hashing
- **AI**: OpenAI GPT-4o-mini with Function Calling
- **Deployment**: Docker Compose (local), Vercel + Railway (production)

## Development Approach

### Spec-Driven Development
1. **Read specifications first** - All specs are in `/specs/phase-2-web/`
2. **Generate code from specs** - Use the detailed specs to generate implementation
3. **Iterate on specs if needed** - If code doesn't meet requirements, refine specs first

### Key Specification Files

| File | Purpose |
|------|---------|
| `overview.md` | Project goals and structure |
| `requirements.md` | Functional and non-functional requirements |
| `architecture.md` | System design and structure |
| `data-models.md` | Database models and schemas |
| `api.md` | REST API endpoints |
| `acceptance.md` | Checklist of acceptance criteria |
| `PLAN.md` | Implementation plan |
| `TASKS.md` | Task tracking |

## Project Structure

```
/
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── main.py          # FastAPI entry point
│   │   ├── config.py        # Settings from environment
│   │   ├── api/             # API routes
│   │   │   ├── deps.py      # Dependencies (auth, db)
│   │   │   └── v1/          # API version 1
│   │   │       ├── auth.py  # Auth endpoints
│   │   │       └── tasks.py # Task endpoints
│   │   ├── core/            # Security utilities
│   │   │   └── security.py  # JWT, bcrypt
│   │   ├── db/              # Database session
│   │   │   └── session.py   # SQLModel engine
│   │   ├── models/          # SQLModel models
│   │   │   ├── user.py      # User model
│   │   │   └── task.py      # Task model
│   │   └── schemas/         # Pydantic schemas
│   │       ├── auth.py      # Auth schemas
│   │       └── task.py      # Task schemas
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # Next.js application
│   ├── app/                 # App Router pages
│   │   ├── layout.tsx       # Root layout
│   │   ├── page.tsx         # Home redirect
│   │   ├── (auth)/          # Auth pages
│   │   │   ├── login/
│   │   │   └── signup/
│   │   └── (protected)/     # Protected pages
│   │       ├── layout.tsx   # Auth check
│   │       └── tasks/       # Task management
│   ├── components/          # React components
│   │   ├── ui/             # Reusable UI
│   │   ├── auth/           # Auth forms
│   │   └── tasks/          # Task components
│   ├── hooks/              # Custom hooks
│   ├── lib/                # Utilities
│   │   ├── api.ts          # API client
│   │   └── auth-context.tsx # Auth provider
│   ├── types/              # TypeScript types
│   └── Dockerfile
├── specs/                   # Specifications
├── docker-compose.yml       # Local development
├── .env.example            # Environment template
├── README.md               # Setup instructions
├── CLAUDE.md               # This file
└── CONSTITUTION.md         # Project principles
```

## Running the Application

### Option 1: Docker Compose (Recommended)
```bash
# Start all services
docker compose up

# Access:
# - Frontend: http://localhost:3000
# - Backend: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/signup | Register new user (201) |
| POST | /api/auth/login | Login, returns JWT (200) |
| GET | /api/auth/me | Get current user (requires auth) |

### Tasks (all require authentication)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/tasks | List user's tasks |
| POST | /api/tasks | Create task (201) |
| GET | /api/tasks/{id} | Get task by ID |
| PUT | /api/tasks/{id} | Update task |
| DELETE | /api/tasks/{id} | Delete task (204) |
| PATCH | /api/tasks/{id}/complete | Toggle completion |

## Data Models

### User
```python
class User(SQLModel, table=True):
    id: UUID (primary key)
    email: str (unique)
    password_hash: str
    created_at: datetime
```

### Task
```python
class Task(SQLModel, table=True):
    id: UUID (primary key)
    user_id: UUID (foreign key)
    title: str (1-200 chars)
    description: str | None (max 1000 chars)
    is_completed: bool
    created_at: datetime
    updated_at: datetime | None
    completed_at: datetime | None
```

## Environment Variables

### Backend (.env)
```
DATABASE_URL=sqlite:///./todos.db  # or postgresql://...
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=1
FRONTEND_URL=http://localhost:3000
DEBUG=true
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Security Features

- JWT tokens with configurable expiration
- bcrypt password hashing
- User isolation (users only see their own tasks)
- CORS configured for frontend origin
- 401 responses redirect to login
- Input validation on both client and server

## Code Quality Requirements

- Type hints on all Python functions
- TypeScript strict mode for frontend
- Proper error handling
- Loading and error states in UI
- Responsive design (mobile-first)
- Accessible (ARIA labels, keyboard navigation)

## Testing Checklist

Before considering Phase 2 complete:

- [x] Application starts without errors
- [x] User can sign up
- [x] User can log in
- [x] User can log out
- [x] User can create tasks
- [x] User can view task list
- [x] User can update tasks
- [x] User can delete tasks
- [x] User can toggle task completion
- [x] Tasks are isolated per user
- [x] Protected routes redirect to login
- [x] Token persists on refresh
- [x] Form validation works
- [x] Error states handled
- [x] Responsive on all screen sizes
- [ ] Deployed to Vercel/Railway

## Next Phase

After Phase 2 is complete, proceed to Phase 3: AI Chatbot
- MCP tools integration
- Natural language task management
- Claude as the interface
