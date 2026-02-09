# Phase 2: Full-Stack Web Application - API Specification

## Base URL

```
Development: http://localhost:8000/api
Production:  https://[your-api].railway.app/api
```

## Authentication

All endpoints except `/api/auth/*` require JWT authentication.

```
Authorization: Bearer <access_token>
```

---

## Auth Endpoints

### POST /api/auth/signup

Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Response: 201 Created**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 400 | INVALID_INPUT | Invalid email format or password too short |
| 409 | EMAIL_EXISTS | Email already registered |

---

### POST /api/auth/login

Authenticate and receive JWT token.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Response: 200 OK**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 401 | INVALID_CREDENTIALS | Invalid email or password |

---

### GET /api/auth/me

Get current authenticated user info.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response: 200 OK**
```json
{
  "id": "uuid-string",
  "email": "user@example.com",
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 401 | UNAUTHORIZED | Invalid or expired token |

---

## Task Endpoints

### GET /api/tasks

List all tasks for the authenticated user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| status | string | all | Filter: `all`, `pending`, `completed` |

**Response: 200 OK**
```json
{
  "tasks": [
    {
      "id": "uuid-string",
      "title": "Complete project",
      "description": "Finish the todo app",
      "is_completed": false,
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": null,
      "completed_at": null
    }
  ],
  "total": 1
}
```

---

### POST /api/tasks

Create a new task.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request:**
```json
{
  "title": "Complete project",
  "description": "Finish the todo app"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| title | string | Yes | 1-200 characters, non-empty |
| description | string | No | Max 1000 characters |

**Response: 201 Created**
```json
{
  "id": "uuid-string",
  "title": "Complete project",
  "description": "Finish the todo app",
  "is_completed": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": null,
  "completed_at": null
}
```

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 400 | INVALID_INPUT | Missing or invalid fields |
| 422 | VALIDATION_ERROR | Validation constraints failed |

---

### GET /api/tasks/{id}

Get a specific task by ID.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response: 200 OK**
```json
{
  "id": "uuid-string",
  "title": "Complete project",
  "description": "Finish the todo app",
  "is_completed": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": null,
  "completed_at": null
}
```

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 404 | NOT_FOUND | Task not found or not owned by user |

---

### PUT /api/tasks/{id}

Update an existing task.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request:**
```json
{
  "title": "Updated title",
  "description": "Updated description"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| title | string | No | 1-200 characters if provided |
| description | string | No | Max 1000 characters |

**Response: 200 OK**
```json
{
  "id": "uuid-string",
  "title": "Updated title",
  "description": "Updated description",
  "is_completed": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-16T08:00:00Z",
  "completed_at": null
}
```

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 404 | NOT_FOUND | Task not found or not owned by user |
| 422 | VALIDATION_ERROR | Validation constraints failed |

---

### DELETE /api/tasks/{id}

Delete a task.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response: 204 No Content**

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 404 | NOT_FOUND | Task not found or not owned by user |

---

### PATCH /api/tasks/{id}/complete

Toggle task completion status.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response: 200 OK**

If task was pending, marks as completed:
```json
{
  "id": "uuid-string",
  "title": "Complete project",
  "description": "Finish the todo app",
  "is_completed": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-16T08:00:00Z",
  "completed_at": "2024-01-16T08:00:00Z"
}
```

If task was completed, marks as pending:
```json
{
  "id": "uuid-string",
  "title": "Complete project",
  "description": "Finish the todo app",
  "is_completed": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-16T09:00:00Z",
  "completed_at": null
}
```

**Errors:**
| Status | Code | Description |
|--------|------|-------------|
| 404 | NOT_FOUND | Task not found or not owned by user |

---

## Common Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request body",
  "code": "INVALID_INPUT"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token",
  "code": "UNAUTHORIZED"
}
```

### 404 Not Found
```json
{
  "detail": "Task not found",
  "code": "NOT_FOUND"
}
```

### 409 Conflict
```json
{
  "detail": "Email already registered",
  "code": "EMAIL_EXISTS"
}
```

### 422 Validation Error
```json
{
  "detail": "Validation error",
  "code": "VALIDATION_ERROR",
  "errors": [
    {
      "field": "title",
      "message": "Title cannot be empty"
    },
    {
      "field": "title",
      "message": "Title cannot exceed 200 characters"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error",
  "code": "INTERNAL_ERROR"
}
```

---

## API Documentation

The FastAPI backend automatically generates interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

---

## Rate Limiting (Future)

| Endpoint Pattern | Limit |
|-----------------|-------|
| /api/auth/* | 10 requests/minute |
| /api/tasks/* | 100 requests/minute |

---

## CORS Configuration

```python
origins = [
    "http://localhost:3000",          # Local development
    "https://your-app.vercel.app",    # Production frontend
]
```
