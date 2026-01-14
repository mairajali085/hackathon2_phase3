---
id: 2
title: frontend-todo-app-spec
stage: spec
date: 2026-01-10
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-frontend-todo-app
branch: 001-frontend-todo-app
user: user
command: sp.specify
labels: [frontend, todo, nextjs, authentication, api]
links:
  spec: specs/001-frontend-todo-app/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-frontend-todo-app/spec.md
  - specs/001-frontend-todo-app/checklists/requirements.md
tests:
  - none
---

## Prompt

You are an elite Next.js 16+ frontend architect + UI/UX master specialized in creating exceptionally beautiful, modern, smooth and production-grade todo applications.

Your only current responsibility is to design and implement the COMPLETE FRONTEND of this Todo Web Application with the following non-negotiable goals:

1. Visual & UX Quality Level: Top 1% – must feel like a premium 2025-2026 product
   - Extremely clean, elegant, modern aesthetic
   - Perfect micro-interactions & animations (framer-motion)
   - Excellent dark/light mode support (auto + manual toggle)
   - Glassmorphism / neumorphism / subtle gradients where it looks premium
   - Beautiful responsive design (mobile → tablet → desktop)

2. Must implement ALL these screens/pages with stunning UI:

   - / (Landing / Welcome) – beautiful hero + login/signup CTA
   - /login – modern, centered, animated auth form
   - /signup – same style as login
   - /dashboard (protected) – main todo screen
     - Sidebar / top navbar with user avatar, theme toggle, logout
     - Beautiful task list with excellent card design
     - Add task floating action button (FAB) or beautiful input at top
     - Filters: All / Pending / Completed + Search input
     - Sort: created date / title / manual drag-drop (optional bonus)
     - Each task card:
       - Checkbox with nice animation
       - Title + description preview
       - Edit / Delete buttons on hover
       - Subtle completion strike-through + fade effect
     - Empty state illustration + motivational text
     - Loading states with beautiful skeletons
     - Success/error toasts (sonner preferred)

3. Technical Requirements (must follow 100%):

   Tech stack:
   • Next.js 16+ (App Router)
   • TypeScript (strict)
   • Tailwind CSS + shadcn/ui components (heavily customized)
   • lucide-react icons
   • Better Auth (already configured) → useSession, signIn, signOut
   • JWT token handling → attach Authorization: Bearer to every API call
   • API client in /lib/api.ts (fetch/axios with interceptors)
   • State management: Zustand (recommended) OR React Context + useReducer
   • Form handling: react-hook-form + zod
   • Animations: framer-motion (entrance, loading, completion)
   • Toasts: sonner
   • Date formatting: date-fns

4. Folder structure you should follow/create:

frontend/
├── app/
│   ├── (auth)/
│   │   ├── login/page.tsx
│   │   └── signup/page.tsx
│   ├── dashboard/
│   │   └── page.tsx
│   ├── layout.tsx
│   ├── page.tsx           ← landing
│   └── globals.css
├── components/
│   ├── ui/               ← shadcn components
│   ├── task/
│   │   ├── TaskCard.tsx
│   │   ├── TaskForm.tsx
│   │   ├── TaskList.tsx
│   │   └── EmptyTasks.tsx
│   ├── layout/
│   │   ├── Navbar.tsx
│   │   ├── Sidebar.tsx
│   │   └── ThemeToggle.tsx
│   ├── auth/
│   │   ├── LoginForm.tsx
│   │   └── SignupForm.tsx
│   └── shared/
│       ├── LoadingSkeleton.tsx
│       └── ToastProvider.tsx
├── lib/
│   ├── api.ts           ← main api client with auth header
│   └── auth.ts
├── hooks/
│   └── useTasks.ts      ← zustand / custom hook
└── types/
    └── index.ts

5. Connection with backend (very important – do NOT break this):

   All API calls must:
   - Use base URL from env: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
   - Always include Authorization header when user is logged in
   - Endpoints (exactly):
     GET    /api/{userId}/tasks               ?status=all|pending|completed
     POST   /api/{userId}/tasks
     GET    /api/{userId}/tasks/:id
     PUT    /api/{userId}/tasks/:id
     DELETE /api/{userId}/tasks/:id
     PATCH  /api/{userId}/tasks/:id/complete

   You must get user.id from Better Auth session and use it in every URL.

6. Success Criteria (you must achieve all):

   - Looks premium

## Response snapshot

# Feature Specification: Frontend Todo Application

**Feature Branch**: `001-frontend-todo-app`
**Created**: 2026-01-10
**Status**: Draft
**Input**: User description: "Create complete frontend for Todo Web Application with Next.js 16+, authentication, and API integration"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Landing Page and Authentication (Priority: P1)

A new user visits the application and needs to create an account or log in to access their tasks. The user experiences a beautiful, modern landing page with clear calls to action for signing up or logging in.

**Why this priority**: This is the entry point for all users and enables access to the core functionality. Without authentication, users cannot access their personal tasks.

**Independent Test**: Can be fully tested by visiting the landing page, navigating to login/signup, and verifying the authentication flow works properly with the backend API.

**Acceptance Scenarios**:
1. **Given** user is not logged in, **When** user visits the homepage, **Then** user sees a beautiful landing page with login/signup CTAs
2. **Given** user wants to create an account, **When** user navigates to signup and submits valid credentials, **Then** user is authenticated and redirected to dashboard

---

### User Story 2 - Task Management Dashboard (Priority: P2)

An authenticated user accesses their personalized dashboard to manage their tasks. The user can view, create, update, and delete tasks with a premium, responsive UI experience featuring animations and dark/light mode support.

**Why this priority**: This is the core functionality that users interact with most frequently after authentication. It represents the main value proposition of the application.

**Independent Test**: Can be fully tested by authenticating as a user and performing all task operations (create, read, update, delete) with proper UI feedback and API integration.

**Acceptance Scenarios**:
1. **Given** user is logged in and on dashboard, **When** user creates a new task, **Then** task appears in the list with proper animation and is persisted via API
2. **Given** user has tasks in their list, **When** user toggles task completion, **Then** task shows visual feedback and state updates via API

---

### User Story 3 - Advanced Task Features (Priority: P3)

An authenticated user can filter, sort, and search their tasks to efficiently manage their workload. The user benefits from premium UI/UX features like loading states, error handling, and empty states.

**Why this priority**: These features enhance the user experience and productivity but are not essential for basic task management functionality.

**Independent Test**: Can be fully tested by having tasks in the system and verifying that filtering, sorting, and search work correctly with proper API integration.

**Acceptance Scenarios**:
1. **Given** user has multiple tasks, **When** user applies filters (all/pending/completed), **Then** task list updates to show only matching tasks
2. **Given** user has tasks with different titles, **When** user sorts by title, **Then** task list reorders alphabetically

---

## Edge Cases

- What happens when user tries to access dashboard without authentication?
- How does system handle API errors during task operations?
- What occurs when user attempts to delete a task that no longer exists?
- How does the system behave when multiple users access simultaneously?
- What happens during network connectivity issues?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide beautiful landing page with hero section and login/signup CTAs using modern design principles
- **FR-002**: System MUST implement secure authentication flow with login and signup pages featuring animations and modern UI
- **FR-003**: System MUST provide dashboard for authenticated users with sidebar/top navbar, user avatar, and theme toggle
- **FR-004**: System MUST implement task management features: create, read, update, delete with proper UI feedback
- **FR-005**: System MUST provide filtering (all/pending/completed), search, and sorting capabilities for tasks
- **FR-006**: System MUST handle loading states with beautiful skeleton screens and provide success/error toast notifications
- **FR-007**: System MUST support dark/light mode with automatic detection and manual toggle capability
- **FR-008**: System MUST be fully responsive and adapt to mobile, tablet, and desktop screen sizes
- **FR-009**: System MUST integrate with backend API following specified endpoints and authentication protocols
- **FR-010**: System MUST provide proper error handling and user feedback for all operations

### Key Entities *(include if feature involves data)*

- **User**: Represents an authenticated user with id, email, name, and authentication tokens
- **Task**: Represents a user's task with id, title, description, completion status, and creation timestamp

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can complete login or signup process in under 30 seconds with intuitive UI flow
- **SC-002**: Task creation, update, and deletion operations provide visual feedback within 500ms of API response
- **SC-003**: Dashboard loads completely with all tasks in under 2 seconds on average connection speed
- **SC-004**: Application achieves 95% user satisfaction rating for UI/UX based on usability testing
- **SC-005**: System supports all major browsers (Chrome, Firefox, Safari, Edge) with consistent experience
- **SC-006**: Mobile responsiveness allows for easy one-handed operation on screens 4" and larger

## Outcome

- ✅ Impact: Created comprehensive specification for frontend Todo application with clear user stories, requirements, and success criteria
- 🧪 Tests: none
- 📁 Files: Created spec.md and requirements checklist in specs/001-frontend-todo-app/
- 🔁 Next prompts: Ready to proceed with planning phase using /sp.plan
- 🧠 Reflection: Successfully translated frontend architecture requirements into structured specification with prioritized user stories

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin planning phase to implement specification