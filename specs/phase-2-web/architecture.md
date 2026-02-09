# Phase 2: Full-Stack Web Application - Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend (Next.js 16+)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │   Pages     │  │ Components  │  │     State Management    │ │
│  │ (App Router)│  │ - TaskList  │  │  - React Query/SWR      │ │
│  │  - /login   │  │ - TaskItem  │  │  - Auth Context         │ │
│  │  - /signup  │  │ - TaskForm  │  │  - Local Storage (JWT)  │ │
│  │  - /tasks   │  │ - Header    │  │                         │ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
│                              Vercel                              │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS/REST
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                           │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    API Layer (Routers)                       ││
│  │  /api/auth/*              /api/tasks/*                       ││
│  │  (Better Auth)            (Task CRUD)                        ││
│  └──────────────────────────┬──────────────────────────────────┘│
│                             │                                    │
│  ┌──────────────────────────┴──────────────────────────────────┐│
│  │                    Service Layer                             ││
│  │  AuthService (Better Auth)         TaskService               ││
│  └──────────────────────────┬──────────────────────────────────┘│
│                             │                                    │
│  ┌──────────────────────────┴──────────────────────────────────┐│
│  │                   Repository Layer (SQLModel)                ││
│  │  User (managed by Better Auth)      TaskRepository           ││
│  └──────────────────────────┬──────────────────────────────────┘│
│                      Railway / Render                            │
└─────────────────────────────┼───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Neon PostgreSQL (Serverless)                   │
│  ┌───────────────────────┐  ┌───────────────────────────────┐  │
│  │    users (Better Auth)│  │           tasks               │  │
│  │    - id (UUID)        │  │    - id (UUID)                │  │
│  │    - email            │  │    - user_id (FK)             │  │
│  │    - password_hash    │  │    - title                    │  │
│  │    - created_at       │  │    - description              │  │
│  └───────────────────────┘  │    - is_completed             │  │
│                             │    - created_at               │  │
│                             │    - updated_at               │  │
│                             │    - completed_at             │  │
│                             └───────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Monorepo Directory Structure

```
/
├── frontend/                      # Next.js Application
│   ├── app/                       # App Router pages
│   │   ├── layout.tsx            # Root layout
│   │   ├── page.tsx              # Home (redirect to /tasks)
│   │   ├── login/
│   │   │   └── page.tsx          # Login page
│   │   ├── signup/
│   │   │   └── page.tsx          # Signup page
│   │   └── tasks/
│   │       ├── page.tsx          # Task list page
│   │       └── [id]/
│   │           └── page.tsx      # Task detail/edit page
│   ├── components/
│   │   ├── auth/
│   │   │   ├── LoginForm.tsx
│   │   │   └── SignupForm.tsx
│   │   ├── tasks/
│   │   │   ├── TaskList.tsx
│   │   │   ├── TaskItem.tsx
│   │   │   ├── TaskForm.tsx
│   │   │   └── TaskFilters.tsx
│   │   └── ui/
│   │       ├── Button.tsx
│   │       ├── Input.tsx
│   │       ├── Modal.tsx
│   │       └── Header.tsx
│   ├── lib/
│   │   ├── api.ts                # API client (fetch wrapper)
│   │   ├── auth.ts               # Auth utilities
│   │   └── utils.ts              # Helper functions
│   ├── hooks/
│   │   ├── useAuth.ts            # Auth state hook
│   │   └── useTasks.ts           # Tasks data hook
│   ├── types/
│   │   ├── task.ts               # Task TypeScript types
│   │   └── auth.ts               # Auth TypeScript types
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── next.config.js
│   └── .env.local                # Frontend environment variables
│
├── backend/                       # FastAPI Application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI application entry
│   │   ├── config.py             # Configuration settings
│   │   ├── dependencies.py       # Dependency injection
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── router.py         # Main API router
│   │   │   ├── auth.py           # Auth endpoints (Better Auth)
│   │   │   └── tasks.py          # Task endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── security.py       # JWT validation
│   │   │   └── exceptions.py     # Custom exceptions
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py           # User SQLModel (Better Auth)
│   │   │   └── task.py           # Task SQLModel
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── task.py           # Task Pydantic schemas
│   │   │   └── auth.py           # Auth Pydantic schemas
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── task_service.py   # Task business logic
│   │   └── db/
│   │       ├── __init__.py
│   │       └── session.py        # Database session (Neon)
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py           # Test fixtures
│   │   ├── test_auth.py
│   │   └── test_tasks.py
│   ├── requirements.txt
│   ├── pyproject.toml
│   └── .env                      # Backend environment variables
│
├── specs/                         # Specifications
│   └── phase-2-web/
│       ├── overview.md
│       ├── requirements.md
│       ├── architecture.md
│       ├── api.md
│       ├── data-models.md
│       └── acceptance.md
│
├── docker-compose.yml            # Local development setup
├── README.md
├── CLAUDE.md
└── CONSTITUTION.md
```

## Docker Compose Setup (Local Development)

```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/todos
      - JWT_SECRET=${JWT_SECRET}
      - FRONTEND_URL=http://localhost:3000
    depends_on:
      - db
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: npm run dev

  db:
    image: postgres:16
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=todos
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
```

## Authentication Flow

```
┌──────────────┐        ┌──────────────┐        ┌──────────────┐
│   Frontend   │        │   Backend    │        │   Neon DB    │
│  (Next.js)   │        │  (FastAPI)   │        │ (PostgreSQL) │
└──────┬───────┘        └──────┬───────┘        └──────┬───────┘
       │                       │                       │
       │  POST /api/auth/signup                        │
       │  {email, password}    │                       │
       │──────────────────────>│                       │
       │                       │   Insert user         │
       │                       │──────────────────────>│
       │                       │<──────────────────────│
       │                       │   Generate JWT        │
       │  {access_token, user} │                       │
       │<──────────────────────│                       │
       │                       │                       │
       │  Store token in       │                       │
       │  localStorage         │                       │
       │                       │                       │
       │  GET /api/tasks       │                       │
       │  Authorization: Bearer│JWT                    │
       │──────────────────────>│                       │
       │                       │   Validate JWT        │
       │                       │   Extract user_id     │
       │                       │   Query tasks         │
       │                       │──────────────────────>│
       │     [tasks]           │<──────────────────────│
       │<──────────────────────│                       │
```

## API Request Flow

```
Request → CORS Middleware → Auth Middleware → Router → Service → Repository → Database
                                ↓
                         JWT Validation
                         User Extraction
```

## Environment Variables

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Backend (.env)
```
DATABASE_URL=postgresql://user:pass@localhost:5432/todos
# For Neon: postgresql://user:pass@ep-xxx.us-east-1.aws.neon.tech/todos?sslmode=require

JWT_SECRET=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=1

FRONTEND_URL=http://localhost:3000
# For production: https://your-app.vercel.app

DEBUG=true
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Production                               │
│                                                                  │
│  ┌─────────────────────┐     ┌─────────────────────┐           │
│  │       Vercel        │     │   Railway/Render    │           │
│  │    (Next.js SSR)    │────>│     (FastAPI)       │           │
│  │                     │     │                     │           │
│  │  - Edge functions   │     │  - Auto-scaling     │           │
│  │  - CDN caching      │     │  - Health checks    │           │
│  │  - SSL automatic    │     │  - SSL automatic    │           │
│  └─────────────────────┘     └──────────┬──────────┘           │
│                                         │                       │
│                              ┌──────────▼──────────┐           │
│                              │   Neon PostgreSQL   │           │
│                              │    (Serverless)     │           │
│                              │                     │           │
│                              │  - Auto-scaling     │           │
│                              │  - Branching        │           │
│                              │  - Connection pool  │           │
│                              └─────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

## Error Handling Strategy

### Backend
```python
# Standard error response format
{
    "detail": "Human readable message",
    "code": "ERROR_CODE"
}

# Validation error format
{
    "detail": "Validation error",
    "code": "VALIDATION_ERROR",
    "errors": [
        {"field": "title", "message": "Title is required"}
    ]
}
```

### Frontend
- Global error boundary for unexpected errors
- Toast notifications for API errors
- Form-level validation errors
- Loading states for async operations

## Security Considerations

1. **JWT Tokens**: Short expiration (1 hour), stored in localStorage
2. **CORS**: Restricted to frontend domain only
3. **SQL Injection**: SQLModel with parameterized queries
4. **XSS**: React's automatic escaping + CSP headers
5. **Password**: Hashed by Better Auth (bcrypt)
6. **HTTPS**: Enforced in production (Vercel/Railway)
