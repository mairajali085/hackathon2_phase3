# Quickstart Guide: Frontend Todo Application

**Feature**: 001-frontend-todo-app
**Date**: 2026-01-10

## Prerequisites

- Node.js 18+ installed
- npm or yarn package manager
- Git for version control
- Access to backend API (FastAPI server running)

## Setup Instructions

### 1. Clone and Navigate to Project

```bash
git clone <repository-url>
cd frontend
```

### 2. Install Dependencies

```bash
npm install
# or
yarn install
```

### 3. Environment Configuration

Create a `.env.local` file in the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000
BETTER_AUTH_SECRET=your-secret-key-here
NEXTAUTH_URL=http://localhost:3000
```

### 4. Initialize Better Auth

Set up the authentication system by configuring the auth provider in your root layout:

```typescript
// app/layout.tsx
import { AuthProvider } from '@/components/auth/Provider';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <AuthProvider>
        <body className={inter.className}>{children}</body>
      </AuthProvider>
    </html>
  );
}
```

### 5. Run Development Server

```bash
npm run dev
# or
yarn dev
```

The application will be available at http://localhost:3000

## Key Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run linter
- `npm run test` - Run tests

## Component Structure

### Essential Components

- **Layout Components** (`components/layout/`):
  - `Navbar.tsx` - Top navigation with user menu
  - `Sidebar.tsx` - Side navigation (collapsible on mobile)
  - `ThemeToggle.tsx` - Dark/light mode switcher

- **Authentication Components** (`components/auth/`):
  - `LoginForm.tsx` - Login form with validation
  - `SignupForm.tsx` - Registration form with validation
  - `ProtectedRoute.tsx` - Higher-order component for route protection

- **Task Components** (`components/task/`):
  - `TaskCard.tsx` - Individual task display with controls
  - `TaskForm.tsx` - Task creation/editing form
  - `TaskList.tsx` - Container for task cards with filtering
  - `EmptyTasks.tsx` - Empty state visualization

- **Utility Components** (`components/shared/`):
  - `LoadingSkeleton.tsx` - Loading state placeholders
  - `ToastProvider.tsx` - Notification system wrapper

### API Integration

The application uses a centralized API client:

```typescript
// lib/api.ts
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth-token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
```

## State Management

The application uses Zustand for state management:

```typescript
// hooks/useTasks.ts
import { create } from 'zustand';
import { Task } from '@/types';

interface TasksState {
  tasks: Task[];
  loading: boolean;
  error: string | null;
  // ... additional state properties
}

export const useTasksStore = create<TasksState>((set) => ({
  // ... state implementation
}));
```

## Theming

The application supports light/dark mode with system preference detection:

1. Theme is stored in localStorage
2. CSS variables define color schemes
3. Theme toggle persists selection
4. System preference is detected on initial load

## Responsive Design

The application is mobile-first with responsive breakpoints:
- Mobile: Up to 640px
- Tablet: 641px to 1024px
- Desktop: 1025px and above

## Common Workflows

### Adding a New Task
1. User clicks "Add Task" button/FAB
2. Task form modal appears
3. User fills in title and description
4. Form validates input
5. API request sent to create task
6. New task appears in list with animation

### Updating Task Status
1. User toggles task completion checkbox
2. Visual feedback provided immediately (optimistic update)
3. API request sent to update task
4. Error handling if request fails
5. Task list updated based on filter settings

### Authentication Flow
1. Unauthenticated user redirected to login
2. User enters credentials
3. Authentication API called
4. JWT token stored securely
5. User redirected to dashboard
6. Session maintained across browser tabs