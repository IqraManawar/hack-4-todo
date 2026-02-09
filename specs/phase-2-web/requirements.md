# Phase 2: Full-Stack Web Application - Requirements

## Functional Requirements

### FR-1: User Authentication

#### FR-1.1: User Signup
- Users can register with email and password
- Email must be unique in the system
- Password must be at least 8 characters
- Better Auth handles user creation and password hashing
- Returns JWT token on successful registration

#### FR-1.2: User Login
- Users can login with email and password
- Returns JWT access token on success
- Access token expires in 1 hour (configurable)
- Invalid credentials return 401 error

#### FR-1.3: JWT Token Management
- All protected API endpoints require valid JWT
- Token stored in localStorage or httpOnly cookie
- Frontend includes token in Authorization header
- Automatic token refresh before expiration

#### FR-1.4: Logout
- User can logout from the application
- Frontend clears stored tokens
- Redirect to login page

### FR-2: Task API

#### FR-2.1: List Tasks
- GET /api/tasks
- Requires authentication
- Returns only current user's tasks
- Supports optional filtering by status
- Returns array of task objects

#### FR-2.2: Create Task
- POST /api/tasks
- Requires authentication
- Associates task with current user
- Required field: title (1-200 characters)
- Optional field: description (max 1000 characters)
- Returns created task with generated ID

#### FR-2.3: Get Task
- GET /api/tasks/{id}
- Requires authentication
- Returns 404 if task not found
- Returns 404 if task belongs to different user (security)
- Returns full task details

#### FR-2.4: Update Task
- PUT /api/tasks/{id}
- Requires authentication
- Validates ownership before update
- Updates title and/or description
- Updates `updated_at` timestamp
- Returns updated task

#### FR-2.5: Delete Task
- DELETE /api/tasks/{id}
- Requires authentication
- Validates ownership before deletion
- Returns 204 No Content on success
- Returns 404 if not found or not owned

#### FR-2.6: Toggle Completion
- PATCH /api/tasks/{id}/complete
- Requires authentication
- Toggles `is_completed` status
- Sets `completed_at` timestamp when completing
- Clears `completed_at` when uncompleting
- Returns updated task

### FR-3: Frontend - Authentication

#### FR-3.1: Login Page
- Email and password input fields
- Form validation before submit
- Error messages for invalid credentials
- Redirect to task list on success
- Link to signup page

#### FR-3.2: Signup Page
- Email and password input fields
- Password confirmation field
- Form validation with error messages
- Redirect to task list on success
- Link to login page

#### FR-3.3: Protected Routes
- Task pages require authentication
- Unauthenticated users redirect to login
- Logout button in header/navigation

### FR-4: Frontend - Task Management

#### FR-4.1: Task List View
- Display all user's tasks
- Show title, description preview, status
- Visual indicator for completed tasks (strikethrough/checkmark)
- Empty state message when no tasks
- Loading state while fetching

#### FR-4.2: Create Task
- Form with title (required) and description (optional)
- Input validation with error messages
- Submit button creates task via API
- New task appears in list immediately

#### FR-4.3: Update Task
- Edit button on each task
- Opens edit form/modal with current values
- Save updates to API
- Cancel button discards changes

#### FR-4.4: Delete Task
- Delete button on each task
- Confirmation dialog before deletion
- Task removed from list immediately

#### FR-4.5: Toggle Completion
- Checkbox or toggle button on each task
- Single click toggles status
- Visual feedback on completion

#### FR-4.6: Real-time Updates
- Refresh task list on focus/visibility change
- Or polling every 30 seconds
- Or optimistic updates on user actions

## Non-Functional Requirements

### NFR-1: Performance
- API response time <200ms for CRUD operations
- Frontend initial load <2 seconds
- Smooth UI interactions (no jank)
- Efficient database queries with indexes

### NFR-2: Security
- JWT tokens with appropriate expiration
- CORS configured for frontend domain only
- SQL injection prevention (SQLModel parameterized queries)
- XSS prevention (React escaping)
- Password hashing (Better Auth handles this)
- HTTPS in production

### NFR-3: Scalability
- Stateless API design (JWT-based auth)
- Neon PostgreSQL connection pooling
- Ready for horizontal scaling

### NFR-4: Responsiveness
- Mobile-first design approach
- Works on screens 320px to 4K
- Touch-friendly tap targets (44px minimum)
- Responsive navigation (hamburger menu on mobile)

### NFR-5: Developer Experience
- OpenAPI/Swagger documentation at /docs
- Hot reload in development
- Clear error messages for debugging
- Environment-based configuration

### NFR-6: Deployment
- Frontend deployable to Vercel
- Backend deployable to Railway/Render
- Environment variables for configuration
- Zero-downtime deployments
