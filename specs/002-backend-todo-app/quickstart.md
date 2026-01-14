# Quickstart Guide: Backend Todo Application

## Prerequisites

- Python 3.11+
- pip package manager
- Virtual environment tool (venv, conda, etc.)
- Neon PostgreSQL account (or local PostgreSQL installation)

## Setup Instructions

### 1. Clone and Navigate to Backend Directory
```bash
cd backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the backend directory:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/todo_db
BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 days
API_V1_STR=/api
PROJECT_NAME=Todo App Backend
FRONTEND_URL=http://localhost:3000
```

### 5. Run Database Migrations (if using production database)
```bash
# If using SQLModel's migration system
python -m alembic upgrade head
```

### 6. Start the Development Server
```bash
# Direct run
python main.py

# Or with uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### Authentication
- `POST /api/auth/signup` - Create new user account
- `POST /api/auth/login` - Authenticate user and get JWT token

### Task Management
- `GET /api/{user_id}/tasks` - Get all tasks for user (with optional filters)
- `POST /api/{user_id}/tasks` - Create new task for user
- `GET /api/{user_id}/tasks/{id}` - Get specific task
- `PUT /api/{user_id}/tasks/{id}` - Update task completely
- `PATCH /api/{user_id}/tasks/{id}/complete` - Toggle task completion
- `DELETE /api/{user_id}/tasks/{id}` - Delete task

## Testing the API

### Using curl (after obtaining JWT token):
```bash
# Get tasks for user
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     http://localhost:8000/api/user123/tasks

# Create a new task
curl -X POST \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -d '{"title":"Sample task", "description":"Task description"}' \
     http://localhost:8000/api/user123/tasks
```

## Development Commands

### Run Tests
```bash
pytest tests/
```

### Format Code
```bash
black .
```

### Lint Code
```bash
flake8 .
```

## Production Deployment

### Environment Variables for Production
```env
DATABASE_URL=postgresql://username:password@neon-host.region.aws.neon.tech/dbname
BETTER_AUTH_SECRET=production-jwt-secret-key
FRONTEND_URL=https://your-frontend-domain.com
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Troubleshooting

### Common Issues:
1. **Database Connection Errors**: Verify DATABASE_URL is correct
2. **JWT Secret Issues**: Ensure BETTER_AUTH_SECRET matches frontend
3. **CORS Issues**: Check FRONTEND_URL matches your frontend domain
4. **Migration Issues**: Run migrations if schema changes exist

### Useful Commands:
```bash
# Check if server is running
curl http://localhost:8000/health

# View server logs
tail -f logs/app.log

# Database shell access
psql $DATABASE_URL
```