# Secure Todo API Backend

This is a secure, full-featured Todo API backend built with FastAPI, SQLModel, and JWT authentication.

## Features

- **Secure Authentication**: JWT-based authentication with signup/login endpoints
- **Task Management**: Full CRUD operations for user tasks with proper isolation
- **Filtering & Sorting**: Advanced filtering and sorting capabilities for task lists
- **Rate Limiting**: Protection against API abuse
- **Comprehensive Logging**: Detailed logging for monitoring and debugging
- **User Isolation**: Strict data isolation between users

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLModel ORM with PostgreSQL support
- **Authentication**: JWT tokens with python-jose
- **Password Hashing**: bcrypt with passlib
- **Rate Limiting**: slowapi
- **Code Quality**: black, flake8, isort

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   ```bash
   # Create a .env file with the following:
   DATABASE_URL=postgresql://username:password@localhost:5432/todo_db
   # or for development with SQLite:
   # DATABASE_URL=sqlite:///./todo_app.db
   BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
   ```

3. Run the application:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Endpoints

### Authentication
- `POST /api/auth/signup` - Create new user account
- `POST /api/auth/login` - Authenticate user

### Task Management
- `GET /api/{user_id}/tasks` - Get all tasks for user (with optional filtering/sorting)
- `POST /api/{user_id}/tasks` - Create new task
- `GET /api/{user_id}/tasks/{id}` - Get specific task
- `PUT /api/{user_id}/tasks/{id}` - Update task completely
- `PATCH /api/{user_id}/tasks/{id}/complete` - Toggle task completion
- `DELETE /api/{user_id}/tasks/{id}` - Delete task

### Health Check
- `GET /` - Root endpoint
- `GET /health` - Health check

## Environment Variables

- `DATABASE_URL`: Database connection string (defaults to SQLite)
- `BETTER_AUTH_SECRET`: JWT secret key (required)
- `JWT_ALGORITHM`: JWT algorithm (defaults to HS256)
- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiry in minutes (defaults to 10080 - 7 days)
- `API_V1_STR`: API prefix (defaults to /api)
- `PROJECT_NAME`: Project name (defaults to "Todo App Backend")
- `FRONTEND_URL`: Frontend URL for CORS (defaults to "http://localhost:3000")

## Rate Limits

- Signup: 5 requests per minute per IP
- Login: 10 requests per minute per IP
- Task listing: 30 requests per minute per IP
- Task creation: 20 requests per minute per IP
- Task updates: 15 requests per minute per IP
- Completion toggles: 20 requests per minute per IP
- Task deletions: 10 requests per minute per IP

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/unit/test_auth.py

# Run with coverage
pytest --cov=.
```

### Code Formatting

```bash
# Format code
black .

# Check linting
flake8 .

# Sort imports
isort .
```

## Security Features

- JWT token validation and expiration
- User isolation (users can only access their own data)
- Rate limiting to prevent abuse
- Input validation and sanitization
- Secure password hashing with bcrypt
- Proper error handling without sensitive information leakage

## Database Schema

The application uses two main tables:

### users
- id (string, primary key)
- email (string, unique, indexed)
- name (string)
- hashed_password (string, not null)
- created_at (datetime)

### tasks
- id (integer, primary key, auto-increment)
- user_id (string, foreign key, indexed)
- title (string, 1-200 chars, not null)
- description (text, optional)
- completed (boolean, default false)
- created_at (datetime)
- updated_at (datetime)

## Error Handling

The API returns structured error responses:

```json
{
  "error": "error message",
  "code": "ERROR_CODE",
  "timestamp": "ISO timestamp",
  "path": "request path"
}
```

Common HTTP status codes:
- 200: Success
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 409: Conflict
- 422: Validation Error
- 429: Rate Limited
- 500: Internal Server Error