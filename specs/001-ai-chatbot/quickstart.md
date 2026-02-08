# Quickstart Guide: Todo AI Chatbot Development

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (or Neon Serverless account)
- Cohere API key stored in COHERE_API_KEY environment variable
- Existing Phase II Todo application (FastAPI + Next.js)

## Setup

### 1. Environment Configuration

```bash
# Backend setup
cd backend
pip install fastapi uvicorn sqlmodel openai cohere python-multipart python-jose[cryptography] passlib[bcrypt]

# Set environment variables
export DATABASE_URL="postgresql://username:password@localhost/dbname"
export COHERE_API_KEY="your-cohere-api-key-here"
export SECRET_KEY="your-secret-key-here"
```

### 2. Database Initialization

```bash
# Run existing Phase II migrations first
python -m alembic upgrade head

# The chatbot will use the same database schema with new tables
# Conversation and Message tables will be created by SQLModel
```

### 3. Backend Service Startup

```bash
# Start the backend with chat functionality
uvicorn src.main:app --reload --port 8000
```

### 4. Frontend Setup

```bash
# Install dependencies
cd frontend
npm install @openai/chat-components

# Start the frontend
npm run dev
```

## Key Components

### 1. MCP Server (Backend)
Location: `src/services/mcp_server.py`
- Handles all database operations for tasks
- Validates user_id on each operation
- Returns structured responses for agent consumption

### 2. TodoChatAgent (Backend)
Location: `src/services/todo_agents.py`
- Processes natural language input
- Selects appropriate MCP tools
- Generates user-friendly responses

### 3. Chat Endpoint (Backend)
Location: `src/api/chat_router.py`
- POST /api/{user_id}/chat
- Loads conversation history from DB
- Runs agent with MCP tools
- Stores responses and returns results

### 4. Chat UI (Frontend)
Location: `components/chat/ChatPanel.tsx`
- OpenAI ChatKit integration
- Chatbot icon visibility
- Conversation history display
- Message sending and receiving

## Development Workflow

### Running the Application

1. Start PostgreSQL database
2. Set environment variables
3. Run backend: `uvicorn src.main:app --reload`
4. Run frontend: `npm run dev`
5. Access frontend at http://localhost:3000

### Testing the Chatbot

1. Log in to the application
2. Click the chatbot icon in the UI
3. Send natural language commands like:
   - "Add a task: Buy groceries"
   - "Complete the meeting task"
   - "Show my pending tasks"

### Debugging Tips

- Check backend logs for MCP tool execution
- Verify user_id is passed correctly in requests
- Monitor Cohere API key validity
- Ensure database connections are properly configured

## Architecture Overview

```
[Frontend] -> [Chat Endpoint] -> [TodoChatAgent] -> [MCP Tools] -> [Database]
     ^                                                      |
     |------------------ Authentication ---------------------|
```

The system maintains statelessness by loading conversation context from the database on each request and storing all state in the database.