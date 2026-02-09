# Phase 2: Full-Stack Web Application - Overview

## Objective

Transform the Phase I console todo application into a modern multi-user web application with a REST API backend and responsive Next.js frontend, deployed to production cloud services.

## Goals

1. Build a FastAPI REST API backend with SQLModel ORM
2. Create a Next.js 16+ frontend with App Router
3. Implement Better Auth with JWT authentication
4. Deploy to Neon PostgreSQL serverless database
5. Deploy frontend to Vercel, backend to Railway/Render

## Feature Levels

### Basic Level (Required)
- REST API with CRUD endpoints for tasks
- Next.js frontend with responsive UI
- User authentication (signup/login)
- JWT-protected API endpoints
- Neon PostgreSQL persistence
- User isolation (each user sees only their tasks)

### Intermediate Level (Stretch)
- JWT refresh tokens with automatic renewal
- Real-time updates (polling or Server-Sent Events)
- Task filtering and search
- Form validation with error messages
- Loading states and optimistic updates

### Advanced Level (Future)
- WebSocket real-time sync
- Offline support with service workers
- Drag-and-drop task reordering
- Keyboard shortcuts
- Dark mode toggle

## Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 16+ (App Router), TypeScript, Tailwind CSS |
| Backend | FastAPI, SQLModel, Python 3.13+ |
| Database | Neon PostgreSQL (serverless) |
| Auth | Better Auth with JWT |
| Frontend Deployment | Vercel |
| Backend Deployment | Railway or Render |
| Local Development | Docker Compose |

## Deliverables

1. **Monorepo Repository Structure:**
   - `/frontend` - Next.js application
   - `/backend` - FastAPI application
   - `/specs` - Updated specifications
   - `docker-compose.yml` - Local development setup

2. **Deployed Applications:**
   - Frontend: `https://[your-app].vercel.app`
   - Backend: `https://[your-api].railway.app` or `.render.com`

3. **Working Web Application:**
   - User authentication (signup/login/logout)
   - Task CRUD operations
   - Responsive design (mobile-first)
   - Real-time updates

## Dependencies

- Phase 1 data models (adapted for PostgreSQL/SQLModel)
- Phase 1 business logic (ported to FastAPI services)

## Success Criteria

- All 5 Basic Level features functional
- Multi-user support with authentication
- API response times <200ms
- Frontend loads in <2 seconds
- Mobile-responsive design
- Production deployments working
- Ready for Phase 3 (AI Chatbot integration)

## API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/tasks | List all tasks for authenticated user |
| POST | /api/tasks | Create new task |
| GET | /api/tasks/{id} | Get specific task |
| PUT | /api/tasks/{id} | Update task |
| DELETE | /api/tasks/{id} | Delete task |
| PATCH | /api/tasks/{id}/complete | Toggle completion status |

## Authentication Flow

1. User signs up with email/password
2. Better Auth creates user and issues JWT
3. Frontend stores JWT token
4. All API requests include JWT in Authorization header
5. Backend validates JWT and extracts user_id
6. User sees only their own tasks
