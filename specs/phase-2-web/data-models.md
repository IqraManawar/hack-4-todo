# Phase 2: Full-Stack Web Application - Data Models

## Database Schema (Neon PostgreSQL)

### users Table (Managed by Better Auth)

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_users_email ON users(email);
```

### tasks Table

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_is_completed ON tasks(is_completed);
CREATE INDEX idx_tasks_user_completed ON tasks(user_id, is_completed);
CREATE INDEX idx_tasks_created_at ON tasks(created_at DESC);
```

---

## SQLModel Models (Backend)

### User Model

```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional

class User(SQLModel, table=True):
    """User model - managed by Better Auth."""
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(max_length=255, unique=True, nullable=False, index=True)
    password_hash: str = Field(max_length=255, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: Optional[datetime] = Field(default=None)
```

### Task Model

```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional

class Task(SQLModel, table=True):
    """Task model for user todo items."""
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", nullable=False, index=True)
    title: str = Field(max_length=200, nullable=False)
    description: Optional[str] = Field(default=None)
    is_completed: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
```

---

## Pydantic Schemas (Backend API)

### Auth Schemas

```python
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from uuid import UUID

class UserSignup(BaseModel):
    """Schema for user registration request."""
    email: EmailStr
    password: str = Field(min_length=8)

class UserLogin(BaseModel):
    """Schema for user login request."""
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    """Schema for user in API responses."""
    id: UUID
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

class AuthResponse(BaseModel):
    """Schema for authentication response."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse

class TokenPayload(BaseModel):
    """Schema for JWT token payload."""
    sub: UUID  # user_id
    exp: datetime
```

### Task Schemas

```python
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional, List

class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)

class TaskUpdate(BaseModel):
    """Schema for updating an existing task."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)

class TaskResponse(BaseModel):
    """Schema for task in API responses."""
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
    """Schema for task list API response."""
    tasks: List[TaskResponse]
    total: int
```

---

## TypeScript Types (Frontend)

### Auth Types

```typescript
// types/auth.ts

export interface User {
  id: string;
  email: string;
  created_at: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface SignupCredentials {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}
```

### Task Types

```typescript
// types/task.ts

export interface Task {
  id: string;
  title: string;
  description: string | null;
  is_completed: boolean;
  created_at: string;
  updated_at: string | null;
  completed_at: string | null;
}

export interface TaskCreate {
  title: string;
  description?: string;
}

export interface TaskUpdate {
  title?: string;
  description?: string;
}

export interface TaskListResponse {
  tasks: Task[];
  total: number;
}

export type TaskFilter = 'all' | 'pending' | 'completed';
```

### API Types

```typescript
// types/api.ts

export interface ApiError {
  detail: string;
  code: string;
  errors?: FieldError[];
}

export interface FieldError {
  field: string;
  message: string;
}

export interface ApiResponse<T> {
  data?: T;
  error?: ApiError;
}
```

---

## Database Connection (Neon PostgreSQL)

### Session Configuration

```python
# backend/app/db/session.py

from sqlmodel import create_engine, Session
from app.config import settings

# Neon PostgreSQL connection string with SSL
# Format: postgresql://user:password@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

def get_session():
    """Dependency for getting database session."""
    with Session(engine) as session:
        yield session
```

### Environment Configuration

```python
# backend/app/config.py

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 1
    FRONTEND_URL: str = "http://localhost:3000"
    DEBUG: bool = False

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## Validation Rules

| Field | Model | Rule |
|-------|-------|------|
| email | User | Valid email format, unique |
| password | User | Minimum 8 characters |
| title | Task | Required, 1-200 characters, non-whitespace |
| description | Task | Optional, max 1000 characters |
| is_completed | Task | Boolean, default false |

---

## Field Defaults

| Field | Default Value |
|-------|---------------|
| id | Auto-generated UUID |
| created_at | Current UTC timestamp |
| updated_at | null (set on update) |
| completed_at | null (set when completed) |
| is_completed | false |
| description | null |

---

## Migration from Phase 1

### Data Mapping

| Phase 1 Field | Phase 2 Field | Notes |
|---------------|---------------|-------|
| id (int) | id (UUID) | New UUID generated |
| title | title | Direct copy |
| description | description | Direct copy |
| is_completed | is_completed | Direct copy |
| created_at | created_at | Direct copy |
| updated_at | updated_at | Direct copy |
| completed_at | completed_at | Direct copy |
| - | user_id | New field, assign to migrating user |

### Migration Script

```python
# scripts/migrate_phase1_data.py

import json
from uuid import uuid4
from datetime import datetime
from sqlmodel import Session
from app.db.session import engine
from app.models.task import Task

def migrate_from_json(json_file: str, user_id: str):
    """Migrate Phase 1 JSON data to Phase 2 database."""
    with open(json_file) as f:
        tasks = json.load(f)

    with Session(engine) as session:
        for task_data in tasks:
            task = Task(
                id=uuid4(),
                user_id=user_id,
                title=task_data["title"],
                description=task_data.get("description"),
                is_completed=task_data.get("is_completed", False),
                created_at=datetime.fromisoformat(task_data["created_at"]),
                updated_at=task_data.get("updated_at"),
                completed_at=task_data.get("completed_at"),
            )
            session.add(task)
        session.commit()
```
