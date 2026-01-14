# API Contract: Todo Application Frontend Integration

**Feature**: 001-frontend-todo-app
**Date**: 2026-01-10

## Base Configuration

**Base URL**: `process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'`
**Authentication**: JWT token in `Authorization: Bearer {token}` header
**Content-Type**: `application/json` for requests
**Response Format**: JSON objects

## Authentication Endpoints

### User Registration
```
POST /api/auth/signup
```

**Request Body**:
```json
{
  "email": "string (required)",
  "password": "string (required, min 8 chars)",
  "name": "string (required)"
}
```

**Response**:
```json
{
  "success": true,
  "user": {
    "id": "string",
    "email": "string",
    "name": "string"
  },
  "token": "string (JWT)"
}
```

**Error Responses**:
- `400`: Validation error
- `409`: User already exists

### User Login
```
POST /api/auth/login
```

**Request Body**:
```json
{
  "email": "string (required)",
  "password": "string (required)"
}
```

**Response**:
```json
{
  "success": true,
  "user": {
    "id": "string",
    "email": "string",
    "name": "string"
  },
  "token": "string (JWT)"
}
```

**Error Responses**:
- `400`: Validation error
- `401`: Invalid credentials

## Task Management Endpoints

### Get User Tasks
```
GET /api/{userId}/tasks
```

**Query Parameters**:
- `status`: "all"|"pending"|"completed" (default: "all")
- `sort`: "created"|"title" (default: "created")
- `order`: "asc"|"desc" (default: "desc")

**Headers**:
- `Authorization: Bearer {token}`

**Response**:
```json
{
  "tasks": [
    {
      "id": "string (UUID)",
      "userId": "string (UUID)",
      "title": "string (1-200 chars)",
      "description": "string (optional)",
      "completed": "boolean",
      "createdAt": "string (ISO 8601)",
      "updatedAt": "string (ISO 8601)"
    }
  ],
  "total": "number",
  "filteredCount": "number"
}
```

**Error Responses**:
- `401`: Unauthorized (invalid/missing token)
- `403`: Forbidden (userId doesn't match token)
- `404`: User not found

### Create Task
```
POST /api/{userId}/tasks
```

**Headers**:
- `Authorization: Bearer {token}`

**Request Body**:
```json
{
  "title": "string (required, 1-200 chars)",
  "description": "string (optional, 0-1000 chars)"
}
```

**Response**:
```json
{
  "task": {
    "id": "string (UUID)",
    "userId": "string (UUID)",
    "title": "string",
    "description": "string (optional)",
    "completed": "boolean (default: false)",
    "createdAt": "string (ISO 8601)",
    "updatedAt": "string (ISO 8601)"
  }
}
```

**Error Responses**:
- `400`: Validation error
- `401`: Unauthorized
- `403`: Forbidden (userId doesn't match token)

### Get Specific Task
```
GET /api/{userId}/tasks/{taskId}
```

**Headers**:
- `Authorization: Bearer {token}`

**Response**:
```json
{
  "task": {
    "id": "string (UUID)",
    "userId": "string (UUID)",
    "title": "string",
    "description": "string (optional)",
    "completed": "boolean",
    "createdAt": "string (ISO 8601)",
    "updatedAt": "string (ISO 8601)"
  }
}
```

**Error Responses**:
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Task not found

### Update Task
```
PUT /api/{userId}/tasks/{taskId}
```

**Headers**:
- `Authorization: Bearer {token}`

**Request Body**:
```json
{
  "title": "string (1-200 chars)",
  "description": "string (0-1000 chars)",
  "completed": "boolean"
}
```

**Response**:
```json
{
  "task": {
    "id": "string (UUID)",
    "userId": "string (UUID)",
    "title": "string",
    "description": "string (optional)",
    "completed": "boolean",
    "createdAt": "string (ISO 8601)",
    "updatedAt": "string (ISO 8601)"
  }
}
```

**Error Responses**:
- `400`: Validation error
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Task not found

### Delete Task
```
DELETE /api/{userId}/tasks/{taskId}
```

**Headers**:
- `Authorization: Bearer {token}`

**Response**:
```json
{
  "success": true,
  "message": "Task deleted successfully"
}
```

**Error Responses**:
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Task not found

### Toggle Task Completion
```
PATCH /api/{userId}/tasks/{taskId}/complete
```

**Headers**:
- `Authorization: Bearer {token}`

**Request Body**:
```json
{
  "completed": "boolean"
}
```

**Response**:
```json
{
  "task": {
    "id": "string (UUID)",
    "userId": "string (UUID)",
    "title": "string",
    "description": "string (optional)",
    "completed": "boolean",
    "createdAt": "string (ISO 8601)",
    "updatedAt": "string (ISO 8601)"
  }
}
```

**Error Responses**:
- `400`: Validation error
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Task not found

## Error Response Format

All error responses follow this format:
```json
{
  "error": "string (error message)",
  "code": "string (error code)",
  "timestamp": "string (ISO 8601)",
  "path": "string (request path)"
}
```

## Rate Limiting

- Anonymous requests: 100/hour
- Authenticated requests: 1000/hour
- Burst limit: 10 requests/second

## Authentication Token Details

- Algorithm: HS256
- Expiration: 7 days (604800 seconds)
- Refresh mechanism: Available via refresh endpoint
- Claims included: userId, email, name, exp, iat