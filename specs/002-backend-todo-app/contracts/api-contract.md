# API Contract: Todo Backend API

## Base URL
```
https://api.yourdomain.com/api
```
For development: `http://localhost:8000/api`

## Authentication
All endpoints require JWT authentication in the Authorization header:
```
Authorization: Bearer {jwt_token}
```

## Common Response Format

### Success Response
```json
{
  "success": true,
  "data": { ... },
  "message": "optional message"
}
```

### Error Response
```json
{
  "error": "error message",
  "code": "ERROR_CODE",
  "timestamp": "ISO timestamp",
  "path": "request path"
}
```

## Endpoints

### Authentication Endpoints

#### POST /auth/signup
Register a new user account.

**Request Body:**
```json
{
  "name": "string (required)",
  "email": "string (required, valid email)",
  "password": "string (required, 8-72 characters)"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "user": {
    "id": "string",
    "email": "string",
    "name": "string"
  },
  "token": "string (JWT token)"
}
```

**Error Responses:**
- 409: User already exists
- 422: Validation error
- 500: Internal server error

#### POST /auth/login
Authenticate user and return JWT token.

**Request Body:**
```json
{
  "email": "string (required)",
  "password": "string (required)"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "user": {
    "id": "string",
    "email": "string",
    "name": "string"
  },
  "token": "string (JWT token)"
}
```

**Error Responses:**
- 401: Invalid credentials
- 422: Validation error
- 500: Internal server error

### Task Management Endpoints

#### GET /{user_id}/tasks
Retrieve all tasks for a specific user with optional filtering and sorting.

**Path Parameters:**
- `user_id`: String representing the user ID

**Query Parameters:**
- `status`: Filter by completion status ("all", "pending", "completed")
- `sort`: Sort by field ("title", "created")
- `order`: Sort direction ("asc", "desc")

**Headers:**
- Authorization: Bearer {token}

**Success Response (200):**
```json
{
  "tasks": [
    {
      "id": integer,
      "user_id": "string",
      "title": "string",
      "description": "string or null",
      "completed": boolean,
      "created_at": "ISO timestamp",
      "updated_at": "ISO timestamp"
    }
  ],
  "total": integer,
  "filtered_count": integer
}
```

**Error Responses:**
- 401: Unauthorized (invalid/missing token)
- 403: Forbidden (user_id doesn't match token)
- 500: Internal server error

#### POST /{user_id}/tasks
Create a new task for the specified user.

**Path Parameters:**
- `user_id`: String representing the user ID

**Headers:**
- Authorization: Bearer {token}

**Request Body:**
```json
{
  "title": "string (1-200 characters, required)",
  "description": "string or null (optional)"
}
```

**Success Response (200):**
```json
{
  "id": integer,
  "user_id": "string",
  "title": "string",
  "description": "string or null",
  "completed": false,
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp"
}
```

**Error Responses:**
- 401: Unauthorized
- 403: Forbidden (user_id doesn't match token)
- 422: Validation error (title length, etc.)
- 500: Internal server error

#### GET /{user_id}/tasks/{task_id}
Retrieve a specific task.

**Path Parameters:**
- `user_id`: String representing the user ID
- `task_id`: Integer representing the task ID

**Headers:**
- Authorization: Bearer {token}

**Success Response (200):**
```json
{
  "id": integer,
  "user_id": "string",
  "title": "string",
  "description": "string or null",
  "completed": boolean,
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp"
}
```

**Error Responses:**
- 401: Unauthorized
- 403: Forbidden (user_id doesn't match token or task doesn't belong to user)
- 404: Task not found
- 500: Internal server error

#### PUT /{user_id}/tasks/{task_id}
Update a task completely.

**Path Parameters:**
- `user_id`: String representing the user ID
- `task_id`: Integer representing the task ID

**Headers:**
- Authorization: Bearer {token}

**Request Body:**
```json
{
  "title": "string (1-200 characters)",
  "description": "string or null",
  "completed": boolean
}
```

**Success Response (200):**
```json
{
  "id": integer,
  "user_id": "string",
  "title": "string",
  "description": "string or null",
  "completed": boolean,
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp"
}
```

**Error Responses:**
- 401: Unauthorized
- 403: Forbidden (user_id doesn't match token or task doesn't belong to user)
- 404: Task not found
- 422: Validation error
- 500: Internal server error

#### PATCH /{user_id}/tasks/{task_id}/complete
Toggle the completion status of a task.

**Path Parameters:**
- `user_id`: String representing the user ID
- `task_id`: Integer representing the task ID

**Headers:**
- Authorization: Bearer {token}

**Request Body:**
```json
{
  "completed": boolean
}
```

**Success Response (200):**
```json
{
  "id": integer,
  "user_id": "string",
  "title": "string",
  "description": "string or null",
  "completed": boolean,
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp"
}
```

**Error Responses:**
- 401: Unauthorized
- 403: Forbidden (user_id doesn't match token or task doesn't belong to user)
- 404: Task not found
- 422: Validation error
- 500: Internal server error

#### DELETE /{user_id}/tasks/{task_id}
Delete a task.

**Path Parameters:**
- `user_id`: String representing the user ID
- `task_id`: Integer representing the task ID

**Headers:**
- Authorization: Bearer {token}

**Success Response (200):**
```json
{
  "success": true,
  "message": "Task deleted successfully"
}
```

**Error Responses:**
- 401: Unauthorized
- 403: Forbidden (user_id doesn't match token or task doesn't belong to user)
- 404: Task not found
- 500: Internal server error

## Security Requirements

### JWT Token Validation
- All endpoints require a valid JWT token in the Authorization header
- Token must not be expired
- Token signature must be valid using the shared secret
- User ID in token must match the user_id in the URL path

### User Isolation
- Users can only access their own tasks
- All queries must filter by the authenticated user's ID
- Unauthorized access attempts return 403 Forbidden

### Input Validation
- All string inputs must be properly sanitized
- Title lengths must be 1-200 characters
- All numeric IDs must be validated
- Email addresses must follow proper format

## Rate Limiting
- Unauthenticated requests: 100/hour per IP
- Authenticated requests: 1000/hour per user
- Burst limit: 10 requests per second

## Error Codes

| Code | Description |
|------|-------------|
| AUTH_001 | Invalid token |
| AUTH_002 | Token expired |
| AUTH_003 | Insufficient permissions |
| VALIDATION_001 | Invalid input format |
| RESOURCE_001 | Resource not found |
| SERVER_001 | Internal server error |