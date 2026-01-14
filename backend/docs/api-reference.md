# API Reference

## Authentication

### POST /api/auth/signup
Register a new user.

**Request Body:**
```json
{
  "name": "string",
  "email": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "success": true,
  "user": {
    "id": "string",
    "email": "string",
    "name": "string"
  },
  "token": "string"
}
```

### POST /api/auth/login
Authenticate a user and return a JWT token.

**Request Body:**
```json
{
  "email": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "success": true,
  "user": {
    "id": "string",
    "email": "string",
    "name": "string"
  },
  "token": "string"
}
```

## Task Management

All task endpoints require a valid JWT token in the Authorization header and follow the format `/api/{user_id}/tasks`.

### GET /api/{user_id}/tasks
Get all tasks for a specific user with optional filtering and sorting.

**Query Parameters:**
- `status`: Filter by completion status (all, pending, completed)
- `sort`: Sort by field (title, created)
- `order`: Sort direction (asc, desc)

**Headers:**
```
Authorization: Bearer {jwt_token}
```

**Response:**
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

### POST /api/{user_id}/tasks
Create a new task for the specified user.

**Headers:**
```
Authorization: Bearer {jwt_token}
```

**Request Body:**
```json
{
  "title": "string (required)",
  "description": "string or null (optional)"
}
```

**Response:**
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

### GET /api/{user_id}/tasks/{task_id}
Get a specific task by ID.

**Headers:**
```
Authorization: Bearer {jwt_token}
```

**Response:**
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

### PUT /api/{user_id}/tasks/{task_id}
Update a task completely.

**Headers:**
```
Authorization: Bearer {jwt_token}
```

**Request Body:**
```json
{
  "title": "string",
  "description": "string or null",
  "completed": boolean
}
```

**Response:**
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

### PATCH /api/{user_id}/tasks/{task_id}/complete
Update the completion status of a task.

**Headers:**
```
Authorization: Bearer {jwt_token}
```

**Request Body:**
```json
{
  "completed": boolean
}
```

**Response:**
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

### DELETE /api/{user_id}/tasks/{task_id}
Delete a task.

**Headers:**
```
Authorization: Bearer {jwt_token}
```

**Response:**
```json
{
  "success": true,
  "message": "Task deleted successfully"
}
```