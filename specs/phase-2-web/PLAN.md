# Phase II Development Plan: Full-Stack Web Application

## Overview

Transform the Phase I console todo application into a production-ready web application with:
- Next.js 16+ frontend (App Router)
- FastAPI backend with SQLModel
- Neon PostgreSQL database
- JWT authentication
- Vercel + Railway deployment

---

## Development Phases

### Phase 2.1: Project Setup & Infrastructure

**Goal:** Establish monorepo structure and development environment

#### Tasks

##### 2.1.1 Monorepo Structure
```
/
├── frontend/                 # Next.js application
├── backend/                  # FastAPI application
├── specs/                    # Specifications (existing)
├── docker-compose.yml        # Local development
├── .env.example             # Environment template
└── README.md                # Updated setup instructions
```

##### 2.1.2 Backend Setup
- [ ] Create `backend/` directory
- [ ] Initialize Python project with UV
- [ ] Install dependencies:
  ```
  fastapi
  uvicorn[standard]
  sqlmodel
  python-jose[cryptography]
  passlib[bcrypt]
  python-multipart
  pydantic-settings
  psycopg2-binary
  ```
- [ ] Create project structure:
  ```
  backend/
  ├── app/
  │   ├── __init__.py
  │   ├── main.py
  │   ├── config.py
  │   ├── api/
  │   │   ├── __init__.py
  │   │   ├── deps.py
  │   │   └── v1/
  │   │       ├── __init__.py
  │   │       ├── auth.py
  │   │       └── tasks.py
  │   ├── core/
  │   │   ├── __init__.py
  │   │   └── security.py
  │   ├── models/
  │   │   ├── __init__.py
  │   │   ├── user.py
  │   │   └── task.py
  │   ├── schemas/
  │   │   ├── __init__.py
  │   │   ├── auth.py
  │   │   └── task.py
  │   └── db/
  │       ├── __init__.py
  │       └── session.py
  ├── requirements.txt
  ├── pyproject.toml
  └── .env.example
  ```

##### 2.1.3 Frontend Setup
- [ ] Create Next.js app with TypeScript:
  ```bash
  npx create-next-app@latest frontend --typescript --tailwind --eslint --app --src-dir=false
  ```
- [ ] Install additional dependencies:
  ```bash
  npm install swr react-hook-form @hookform/resolvers zod
  npm install -D @tailwindcss/forms
  ```
- [ ] Create project structure:
  ```
  frontend/
  ├── app/
  │   ├── layout.tsx
  │   ├── page.tsx
  │   ├── globals.css
  │   ├── (auth)/
  │   │   ├── login/page.tsx
  │   │   └── signup/page.tsx
  │   └── (protected)/
  │       ├── layout.tsx
  │       └── tasks/page.tsx
  ├── components/
  │   ├── auth/
  │   ├── tasks/
  │   └── ui/
  ├── lib/
  │   ├── api.ts
  │   ├── auth.ts
  │   └── utils.ts
  ├── hooks/
  │   ├── use-auth.ts
  │   └── use-tasks.ts
  └── types/
      ├── auth.ts
      └── task.ts
  ```

##### 2.1.4 Database Setup (Neon)
- [ ] Create Neon account (neon.tech)
- [ ] Create new project
- [ ] Copy connection string
- [ ] Create `.env` files with DATABASE_URL
- [ ] Test connection

##### 2.1.5 Docker Compose (Local Dev)
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/todos
      - JWT_SECRET=dev-secret-change-in-production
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

**Deliverables:**
- Working monorepo structure
- Backend runs with `uvicorn app.main:app --reload`
- Frontend runs with `npm run dev`
- Database connection verified
- Docker Compose starts all services

---

### Phase 2.2: Authentication System

**Goal:** Implement complete JWT authentication

#### Tasks

##### 2.2.1 Backend: Security Core
```python
# backend/app/core/security.py
from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(user_id: str) -> str:
    expire = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        return None
```

##### 2.2.2 Backend: User Model
```python
# backend/app/models/user.py
from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4
from datetime import datetime

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

##### 2.2.3 Backend: Auth Endpoints
- [ ] POST /api/auth/signup
- [ ] POST /api/auth/login
- [ ] GET /api/auth/me

##### 2.2.4 Backend: Auth Dependency
```python
# backend/app/api/deps.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from app.db.session import get_db
from app.core.security import decode_token
from app.models.user import User

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    token = credentials.credentials
    payload = decode_token(token)

    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("sub")
    user = db.exec(select(User).where(User.id == user_id)).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
```

##### 2.2.5 Frontend: Auth Context
- [ ] Create AuthProvider with login/signup/logout
- [ ] Store token in localStorage
- [ ] Auto-load user on mount
- [ ] Handle token expiration

##### 2.2.6 Frontend: Auth Pages
- [ ] Login page with form validation
- [ ] Signup page with password confirmation
- [ ] Protected route wrapper
- [ ] Redirect logic

**Deliverables:**
- User can sign up with email/password
- User can log in and receive JWT
- Protected endpoints require valid JWT
- Frontend stores and sends token
- Auth state persists on refresh

---

### Phase 2.3: Task API Implementation

**Goal:** Complete CRUD API for tasks with user isolation

#### Tasks

##### 2.3.1 Backend: Task Model
```python
# backend/app/models/task.py
from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4
from datetime import datetime
from typing import Optional

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    title: str = Field(max_length=200)
    description: Optional[str] = None
    is_completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
```

##### 2.3.2 Backend: Task Schemas
```python
# backend/app/schemas/task.py
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, List

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)

class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    is_completed: bool
    created_at: datetime
    updated_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

class TaskListResponse(BaseModel):
    tasks: List[TaskResponse]
    total: int
```

##### 2.3.3 Backend: Task Endpoints
- [ ] GET /api/tasks - List user's tasks
- [ ] POST /api/tasks - Create task
- [ ] GET /api/tasks/{id} - Get task (with ownership check)
- [ ] PUT /api/tasks/{id} - Update task
- [ ] DELETE /api/tasks/{id} - Delete task
- [ ] PATCH /api/tasks/{id}/complete - Toggle completion

##### 2.3.4 Backend: User Isolation
```python
# All queries filter by user_id
tasks = db.exec(
    select(Task)
    .where(Task.user_id == current_user.id)
    .order_by(Task.created_at.desc())
).all()
```

##### 2.3.5 Backend: Error Handling
```python
# Return 404 for tasks not owned by user (security)
task = db.exec(
    select(Task)
    .where(Task.id == task_id)
    .where(Task.user_id == current_user.id)
).first()

if not task:
    raise HTTPException(status_code=404, detail="Task not found")
```

**Deliverables:**
- All 6 endpoints implemented
- User isolation enforced
- Proper error responses
- API documentation at /docs
- Tested with Postman/curl

---

### Phase 2.4: Frontend Task Management

**Goal:** Build responsive task management UI

#### Tasks

##### 2.4.1 API Client
```typescript
// frontend/lib/api.ts
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiClient {
  private getHeaders(): HeadersInit {
    const token = localStorage.getItem('access_token');
    return {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
    };
  }

  async get<T>(endpoint: string): Promise<T> {
    const res = await fetch(`${API_URL}${endpoint}`, {
      headers: this.getHeaders(),
    });
    if (res.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  }

  async post<T>(endpoint: string, data: unknown): Promise<T> {
    const res = await fetch(`${API_URL}${endpoint}`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  }

  async put<T>(endpoint: string, data: unknown): Promise<T> {
    const res = await fetch(`${API_URL}${endpoint}`, {
      method: 'PUT',
      headers: this.getHeaders(),
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  }

  async patch<T>(endpoint: string): Promise<T> {
    const res = await fetch(`${API_URL}${endpoint}`, {
      method: 'PATCH',
      headers: this.getHeaders(),
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  }

  async delete(endpoint: string): Promise<void> {
    const res = await fetch(`${API_URL}${endpoint}`, {
      method: 'DELETE',
      headers: this.getHeaders(),
    });
    if (!res.ok) throw new Error(await res.text());
  }
}

export const api = new ApiClient();
```

##### 2.4.2 SWR Hooks
```typescript
// frontend/hooks/use-tasks.ts
import useSWR from 'swr';
import { api } from '@/lib/api';
import type { TaskListResponse } from '@/types/task';

export function useTasks() {
  const { data, error, isLoading, mutate } = useSWR<TaskListResponse>(
    '/api/tasks',
    (url) => api.get(url)
  );

  return {
    tasks: data?.tasks ?? [],
    total: data?.total ?? 0,
    isLoading,
    isError: !!error,
    refresh: mutate,
  };
}
```

##### 2.4.3 Task Components
- [ ] TaskList - Display all tasks
- [ ] TaskItem - Single task with actions
- [ ] TaskForm - Create/edit form with validation
- [ ] TaskFilters - Status filter (all/pending/completed)

##### 2.4.4 UI Components
- [ ] Button - Primary, secondary variants
- [ ] Input - With label and error state
- [ ] Modal - For edit/delete confirmation
- [ ] LoadingSpinner - Loading indicator
- [ ] EmptyState - No tasks message

##### 2.4.5 Task Actions
- [ ] Create task with form
- [ ] Edit task inline or modal
- [ ] Delete with confirmation
- [ ] Toggle completion with checkbox
- [ ] Optimistic updates

**Deliverables:**
- Task list displays all tasks
- Can create new tasks
- Can edit existing tasks
- Can delete tasks with confirmation
- Can toggle completion
- Responsive on mobile/desktop

---

### Phase 2.5: Polish & Integration

**Goal:** Complete integration, testing, and polish

#### Tasks

##### 2.5.1 Error Handling
- [ ] Global error boundary
- [ ] Toast notifications for errors
- [ ] Form validation errors
- [ ] Network error handling
- [ ] 401 redirect to login

##### 2.5.2 Loading States
- [ ] Skeleton loaders for lists
- [ ] Button loading states
- [ ] Page loading indicators
- [ ] Optimistic updates

##### 2.5.3 Responsive Design
- [ ] Mobile menu (hamburger)
- [ ] Touch-friendly tap targets
- [ ] Proper spacing on all screens
- [ ] Test on 320px, 768px, 1024px+

##### 2.5.4 Accessibility
- [ ] Form labels
- [ ] Focus indicators
- [ ] Keyboard navigation
- [ ] ARIA attributes
- [ ] Color contrast

##### 2.5.5 Testing
- [ ] Manual testing of all flows
- [ ] Test multi-user isolation
- [ ] Test error scenarios
- [ ] Test on different browsers
- [ ] Performance check

**Deliverables:**
- Polished UI with loading states
- Error handling throughout
- Mobile-responsive design
- Accessible interface
- All user flows tested

---

### Phase 2.6: Deployment

**Goal:** Deploy to production

#### Tasks

##### 2.6.1 Neon Database (Production)
- [ ] Use existing Neon project (or create new)
- [ ] Run migrations/create tables
- [ ] Verify connection from local

##### 2.6.2 Backend Deployment (Railway)
- [ ] Create Railway account
- [ ] Connect GitHub repo
- [ ] Configure environment variables:
  ```
  DATABASE_URL=postgresql://...neon.tech...
  JWT_SECRET=<generate-secure-key>
  JWT_ALGORITHM=HS256
  JWT_EXPIRATION_HOURS=1
  FRONTEND_URL=https://your-app.vercel.app
  ```
- [ ] Deploy and get URL
- [ ] Test API endpoints

##### 2.6.3 Frontend Deployment (Vercel)
- [ ] Create Vercel account (or use existing)
- [ ] Import GitHub repo
- [ ] Set root directory to `frontend/`
- [ ] Configure environment variables:
  ```
  NEXT_PUBLIC_API_URL=https://your-api.railway.app
  ```
- [ ] Deploy and get URL
- [ ] Update CORS in backend

##### 2.6.4 Final Configuration
- [ ] Update backend CORS with Vercel URL
- [ ] Update backend FRONTEND_URL
- [ ] Re-deploy backend if needed
- [ ] Test full flow on production

##### 2.6.5 Verification
- [ ] Sign up works
- [ ] Login works
- [ ] Task CRUD works
- [ ] User isolation works
- [ ] Mobile responsive
- [ ] HTTPS working

**Deliverables:**
- Frontend live on Vercel
- Backend live on Railway
- Database on Neon
- Full application working
- Demo-ready

---

## Implementation Order

```
Phase 2.1: Setup (Foundation)
    ├── Monorepo structure
    ├── Backend skeleton
    ├── Frontend skeleton
    └── Database connection

Phase 2.2: Auth (Core Feature)
    ├── Security utilities
    ├── User model
    ├── Auth endpoints
    └── Frontend auth

Phase 2.3: Task API (Backend Complete)
    ├── Task model
    ├── CRUD endpoints
    └── User isolation

Phase 2.4: Task UI (Frontend Complete)
    ├── API client
    ├── Task components
    └── Full CRUD UI

Phase 2.5: Polish (Quality)
    ├── Error handling
    ├── Loading states
    └── Responsive design

Phase 2.6: Deploy (Production)
    ├── Neon setup
    ├── Railway deploy
    └── Vercel deploy
```

---

## File Checklist

### Backend Files to Create

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry
│   ├── config.py                  # Settings with pydantic
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py                # get_db, get_current_user
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── auth.py            # signup, login, me
│   │       └── tasks.py           # CRUD endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   └── security.py            # JWT, password hashing
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                # User SQLModel
│   │   └── task.py                # Task SQLModel
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py                # Auth Pydantic schemas
│   │   └── task.py                # Task Pydantic schemas
│   └── db/
│       ├── __init__.py
│       └── session.py             # Engine, get_db
├── requirements.txt
├── pyproject.toml
├── Dockerfile
└── .env.example
```

### Frontend Files to Create

```
frontend/
├── app/
│   ├── layout.tsx                 # Root layout with providers
│   ├── page.tsx                   # Home redirect
│   ├── globals.css                # Tailwind + custom styles
│   ├── (auth)/
│   │   ├── login/
│   │   │   └── page.tsx           # Login page
│   │   └── signup/
│   │       └── page.tsx           # Signup page
│   └── (protected)/
│       ├── layout.tsx             # Auth check wrapper
│       └── tasks/
│           └── page.tsx           # Task list page
├── components/
│   ├── auth/
│   │   ├── login-form.tsx
│   │   └── signup-form.tsx
│   ├── tasks/
│   │   ├── task-list.tsx
│   │   ├── task-item.tsx
│   │   └── task-form.tsx
│   └── ui/
│       ├── button.tsx
│       ├── input.tsx
│       └── modal.tsx
├── lib/
│   ├── api.ts                     # API client
│   ├── auth-context.tsx           # Auth provider
│   └── utils.ts                   # Helpers
├── hooks/
│   ├── use-auth.ts                # Auth hook
│   └── use-tasks.ts               # Tasks SWR hook
├── types/
│   ├── auth.ts                    # Auth types
│   └── task.ts                    # Task types
├── package.json
├── tailwind.config.js
├── next.config.js
├── Dockerfile
└── .env.example
```

### Root Files to Create

```
/
├── docker-compose.yml             # Local development
├── .env.example                   # Environment template
└── README.md                      # Updated with Phase 2 setup
```

---

## Commands Reference

### Local Development

```bash
# Start all services
docker compose up

# Or run separately:

# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

### Database

```bash
# Create tables (auto-create on startup)
# Or with Alembic:
cd backend
alembic upgrade head
```

### Deployment

```bash
# Railway
railway login
railway up

# Vercel (automatic via GitHub)
# Or manual:
vercel --prod
```

---

## Success Criteria Checklist

### Authentication
- [ ] User can sign up with email/password
- [ ] User can log in and receive JWT
- [ ] User can log out
- [ ] Protected routes redirect to login
- [ ] Token persists on refresh

### Task Management
- [ ] User can create tasks
- [ ] User can view their tasks
- [ ] User can edit tasks
- [ ] User can delete tasks (with confirmation)
- [ ] User can toggle task completion
- [ ] User only sees their own tasks

### User Experience
- [ ] Responsive on mobile (320px)
- [ ] Responsive on desktop (1024px+)
- [ ] Loading states visible
- [ ] Error messages displayed
- [ ] Form validation works

### Deployment
- [ ] Frontend live on Vercel
- [ ] Backend live on Railway
- [ ] Database on Neon
- [ ] HTTPS working
- [ ] Full flow tested in production

---

## Notes

### Security Reminders
- Never commit `.env` files
- Use strong JWT_SECRET in production
- Enable HTTPS only in production
- Validate all user input
- Hash passwords with bcrypt

### Performance Tips
- Use Neon's connection pooler
- Enable SWR caching
- Optimize images with Next.js
- Minimize bundle size

### Common Issues
- CORS errors: Check allowed origins
- 401 errors: Check token expiration
- Database errors: Check connection string
- Vercel errors: Check environment variables
