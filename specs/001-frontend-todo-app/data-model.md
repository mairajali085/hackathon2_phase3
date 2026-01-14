# Data Model: Frontend Todo Application

**Feature**: 001-frontend-todo-app
**Date**: 2026-01-10

## Entity Definitions

### User Entity

**Description**: Represents an authenticated user of the application

**Fields**:
- `id`: string - Unique identifier for the user (UUID format)
- `email`: string - User's email address (used for login)
- `name`: string - Display name for the user
- `createdAt`: string - Timestamp of account creation (ISO 8601 format)
- `avatarUrl?`: string - Optional URL to user's profile image

**Validation Rules**:
- `id`: Required, must be UUID format
- `email`: Required, must be valid email format
- `name`: Required, 1-50 characters
- `createdAt`: Required, must be valid ISO 8601 date string

### Task Entity

**Description**: Represents a task item belonging to a user

**Fields**:
- `id`: string - Unique identifier for the task (UUID format)
- `userId`: string - Foreign key linking to the owning user
- `title`: string - Title of the task (required)
- `description?`: string - Optional detailed description of the task
- `completed`: boolean - Whether the task is completed (default: false)
- `createdAt`: string - Timestamp of task creation (ISO 8601 format)
- `updatedAt`: string - Timestamp of last update (ISO 8601 format)

**Validation Rules**:
- `id`: Required, must be UUID format
- `userId`: Required, must be valid user ID
- `title`: Required, 1-200 characters
- `description`: Optional, 0-1000 characters
- `completed`: Required, boolean value
- `createdAt`: Required, must be valid ISO 8601 date string
- `updatedAt`: Required, must be valid ISO 8601 date string

## State Transitions

### Task State Transitions

**Incomplete → Complete**:
- Trigger: User toggles completion checkbox
- Action: Update `completed` field to `true`
- Effects: Visual indication of completion (strikethrough, fade, animation)

**Complete → Incomplete**:
- Trigger: User toggles completion checkbox
- Action: Update `completed` field to `false`
- Effects: Visual indication of incompleteness

**Creation**:
- Trigger: User submits new task form
- Action: Create new task with `completed: false`
- Effects: Add to task list with animation

**Update**:
- Trigger: User modifies task title/description
- Action: Update task fields
- Effects: Update in task list with visual feedback

**Deletion**:
- Trigger: User deletes task
- Action: Remove task from system
- Effects: Remove from task list with animation

## Relationships

### User → Task
- One-to-many relationship
- A user can own multiple tasks
- Tasks are deleted when user is deleted (cascade delete)
- Tasks are filtered by userId for user isolation

## Frontend-Specific Considerations

### Client-Side State Management

**Local State**:
- Form inputs for task creation/editing
- Filter and sort settings
- Loading states
- Error messages

**Global State** (managed by Zustand):
- Authenticated user information
- Task list
- Theme preference
- Network status

### Data Validation

**Client-Side Validation**:
- Form validation using react-hook-form + zod
- Real-time feedback for form inputs
- Prevent submission of invalid data

**Server-Side Validation**:
- Backend API validates all incoming data
- Client handles server validation errors gracefully
- User receives clear error messages