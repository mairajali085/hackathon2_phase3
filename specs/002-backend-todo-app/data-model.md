# Data Model: Backend Todo Application

## Core Entities

### User
Represents an authenticated user managed by Better Auth
- **id** (string): Unique identifier for the user (primary key)
- **email** (string): User's email address (unique, indexed)
- **name** (string): User's display name
- **created_at** (datetime): Timestamp when user account was created

### Task
Represents a user's task with title, description, and completion status
- **id** (integer): Unique identifier for the task (primary key, auto-increment)
- **user_id** (string): Foreign key linking to the user who owns this task (indexed)
- **title** (string): Task title (1-200 characters, required)
- **description** (string, optional): Detailed task description
- **completed** (boolean): Whether the task is completed (default: false)
- **created_at** (datetime): Timestamp when task was created (indexed)
- **updated_at** (datetime): Timestamp when task was last updated

## Relationships

### User to Tasks
- One-to-many relationship: One user can have many tasks
- Foreign key constraint: tasks.user_id references users.id
- Cascade delete: Tasks are deleted when user is deleted (if implemented)
- Indexing: tasks.user_id is indexed for efficient user-specific queries

## Validation Rules

### Task Validation
- **title**: Required field, 1-200 characters
- **description**: Optional, max length should be reasonable (e.g., 1000 characters)
- **completed**: Boolean, default to false
- **user_id**: Required, must reference an existing user

### User Validation
- **email**: Required, unique, valid email format
- **name**: Required, reasonable length limits

## State Transitions

### Task State Transitions
- **Created**: When task is initially created, completed = false
- **Updated**: When task details are modified, updated_at is refreshed
- **Completed**: When task completion status is toggled to true
- **Uncompleted**: When task completion status is toggled to false
- **Deleted**: When task is removed from the system

## Database Schema

```sql
-- Tasks table with proper constraints and indexes
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR(255) NOT NULL,
    title VARCHAR(200) NOT NULL CHECK(LENGTH(title) >= 1 AND LENGTH(title) <= 200),
    description TEXT,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_completed ON tasks(completed);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
```

## API Contract Implications

### Query Parameters
- **status**: Filter by completion status (all, pending, completed)
- **sort**: Sort by field (title, created)
- **order**: Sort direction (asc, desc)

### Response Formats
- **Single Task**: Complete task object with all fields
- **Task List**: Array of task objects with pagination metadata
- **Error Responses**: Consistent error format with code, message, and path

## Constraints and Business Rules

### Data Integrity
- Tasks must belong to valid users
- Task titles must be between 1-200 characters
- User isolation: Users can only access their own tasks

### Access Control
- Authentication required for all endpoints
- Authorization: Verify user_id in URL matches JWT token subject
- No cross-user access allowed