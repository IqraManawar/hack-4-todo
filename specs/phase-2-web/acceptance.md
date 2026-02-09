# Phase 2: Full-Stack Web Application - Acceptance Criteria

## AC-1: User Authentication

### AC-1.1: User Signup
- [ ] User can register with valid email and password
- [ ] Password minimum 8 characters enforced
- [ ] Duplicate email shows appropriate error (409 Conflict)
- [ ] Successful registration returns JWT token and user data
- [ ] User is automatically logged in after signup

### AC-1.2: User Login
- [ ] Valid credentials return JWT access token
- [ ] Invalid credentials return 401 error with message
- [ ] Token includes user ID in payload
- [ ] Token has correct expiration (1 hour)

### AC-1.3: Protected Routes
- [ ] API endpoints without token return 401
- [ ] API endpoints with invalid token return 401
- [ ] API endpoints with expired token return 401
- [ ] Valid token grants access to protected endpoints

### AC-1.4: Logout
- [ ] Logout clears token from frontend storage
- [ ] User is redirected to login page
- [ ] Protected routes become inaccessible

---

## AC-2: Task API

### AC-2.1: List Tasks (GET /api/tasks)
- [ ] Returns only authenticated user's tasks
- [ ] Returns empty array when no tasks exist
- [ ] Returns total count with tasks
- [ ] Tasks sorted by created_at descending (newest first)
- [ ] Optional status filter works (all/pending/completed)

### AC-2.2: Create Task (POST /api/tasks)
- [ ] Creates task with valid title
- [ ] Task associated with authenticated user
- [ ] Description is optional
- [ ] Returns created task with generated UUID
- [ ] Empty/whitespace title returns 422 error
- [ ] Title over 200 chars returns 422 error
- [ ] Description over 1000 chars returns 422 error

### AC-2.3: Get Task (GET /api/tasks/{id})
- [ ] Returns task details for valid ID
- [ ] Returns 404 for non-existent task
- [ ] Returns 404 for task owned by different user (not 403)
- [ ] Invalid UUID format returns 422 error

### AC-2.4: Update Task (PUT /api/tasks/{id})
- [ ] Updates title when provided
- [ ] Updates description when provided
- [ ] Sets updated_at timestamp on change
- [ ] Returns 404 for non-existent task
- [ ] Returns 404 for task owned by different user
- [ ] Validation errors return 422

### AC-2.5: Delete Task (DELETE /api/tasks/{id})
- [ ] Deletes task and returns 204 No Content
- [ ] Returns 404 for non-existent task
- [ ] Returns 404 for task owned by different user
- [ ] Deleted task no longer appears in list

### AC-2.6: Toggle Completion (PATCH /api/tasks/{id}/complete)
- [ ] Toggles is_completed from false to true
- [ ] Toggles is_completed from true to false
- [ ] Sets completed_at when marking complete
- [ ] Clears completed_at when marking incomplete
- [ ] Sets updated_at on toggle
- [ ] Returns updated task

---

## AC-3: Frontend - Authentication Pages

### AC-3.1: Login Page
- [ ] Email input with validation
- [ ] Password input (masked)
- [ ] Submit button triggers login
- [ ] Loading state during API call
- [ ] Error message for invalid credentials
- [ ] Redirect to /tasks on success
- [ ] Link to signup page

### AC-3.2: Signup Page
- [ ] Email input with validation
- [ ] Password input (masked, min 8 chars)
- [ ] Password confirmation field
- [ ] Submit button triggers registration
- [ ] Loading state during API call
- [ ] Error messages for validation failures
- [ ] Redirect to /tasks on success
- [ ] Link to login page

### AC-3.3: Auth State Persistence
- [ ] Token stored in localStorage
- [ ] User stays logged in on page refresh
- [ ] Expired token triggers re-authentication

---

## AC-4: Frontend - Task Management

### AC-4.1: Task List Page
- [ ] Displays all user's tasks
- [ ] Shows task title prominently
- [ ] Shows description (or preview)
- [ ] Shows completion status (checkbox/icon)
- [ ] Empty state when no tasks
- [ ] Loading state while fetching

### AC-4.2: Create Task
- [ ] Add task button/form visible
- [ ] Title input (required)
- [ ] Description input (optional)
- [ ] Submit creates task via API
- [ ] New task appears in list immediately
- [ ] Form clears after successful creation
- [ ] Validation errors displayed

### AC-4.3: Update Task
- [ ] Edit button on each task
- [ ] Opens edit form/modal
- [ ] Pre-filled with current values
- [ ] Save button updates task
- [ ] Cancel button discards changes
- [ ] Updated task reflects changes

### AC-4.4: Delete Task
- [ ] Delete button on each task
- [ ] Confirmation dialog before deletion
- [ ] Task removed from list on confirm
- [ ] Cancel keeps task in list

### AC-4.5: Toggle Completion
- [ ] Checkbox or toggle on each task
- [ ] Click toggles completion status
- [ ] Visual feedback (strikethrough/checkmark)
- [ ] API called on toggle
- [ ] Optimistic update for responsiveness

### AC-4.6: Real-time Updates
- [ ] List refreshes on page focus/visibility
- [ ] OR: Polling updates every 30 seconds
- [ ] OR: Optimistic updates with server sync

---

## AC-5: Non-Functional Requirements

### AC-5.1: Performance
- [ ] API responses <200ms (local development)
- [ ] Frontend initial load <2 seconds
- [ ] No UI jank during interactions
- [ ] Efficient re-renders (no unnecessary)

### AC-5.2: Responsiveness
- [ ] Works on mobile (320px width)
- [ ] Works on tablet (768px width)
- [ ] Works on desktop (1024px+ width)
- [ ] Touch-friendly tap targets (44px min)
- [ ] Readable text at all sizes

### AC-5.3: Accessibility
- [ ] All form inputs have labels
- [ ] Keyboard navigation works
- [ ] Focus indicators visible
- [ ] Error messages associated with fields
- [ ] Color is not sole indicator of state

### AC-5.4: Security
- [ ] Passwords hashed (Better Auth)
- [ ] JWT tokens have reasonable expiry
- [ ] CORS configured correctly
- [ ] No sensitive data in console logs
- [ ] HTTPS in production

---

## AC-6: Deployment

### AC-6.1: Local Development (Docker Compose)
- [ ] `docker compose up` starts all services
- [ ] Backend accessible at localhost:8000
- [ ] Frontend accessible at localhost:3000
- [ ] Database persists between restarts
- [ ] Hot reload works for development

### AC-6.2: Production Deployment
- [ ] Frontend deployed to Vercel
- [ ] Backend deployed to Railway/Render
- [ ] Database on Neon PostgreSQL
- [ ] Environment variables configured
- [ ] HTTPS working on all endpoints
- [ ] CORS allows production frontend

---

## Test Scenarios

### Scenario 1: New User Registration
```
1. User visits /signup
2. Enters email and password
3. Confirms password
4. Clicks Sign Up
5. Sees loading state
6. Redirected to /tasks (empty state)
7. Creates first task
8. Sees task in list
```

### Scenario 2: Returning User Login
```
1. User visits /login
2. Enters credentials
3. Clicks Login
4. Redirected to /tasks
5. Sees previous tasks
6. Marks task complete
7. Logs out
8. Redirected to /login
```

### Scenario 3: Task CRUD Operations
```
1. User creates task "Buy groceries"
2. Task appears in list
3. User edits title to "Buy groceries and cook dinner"
4. Changes reflected in list
5. User marks task complete
6. Task shows completed status
7. User deletes task
8. Task removed from list
```

### Scenario 4: Multi-User Isolation
```
1. User A creates task "User A task"
2. User B logs in
3. User B sees empty list (not User A's tasks)
4. User B creates "User B task"
5. User A logs back in
6. User A sees only "User A task"
```

---

## Definition of Done

Phase 2 is complete when:

1. [ ] All acceptance criteria above are checked
2. [ ] API documentation accessible at /docs
3. [ ] Docker Compose setup works out of the box
4. [ ] Frontend deployed to Vercel
5. [ ] Backend deployed to Railway/Render
6. [ ] Database running on Neon PostgreSQL
7. [ ] Mobile-responsive design verified
8. [ ] No critical security vulnerabilities
9. [ ] Ready for Phase 3 (AI Chatbot integration)
