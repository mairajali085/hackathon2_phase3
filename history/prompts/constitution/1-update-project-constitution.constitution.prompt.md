---
id: 1
title: update-project-constitution
stage: constitution
date: 2026-01-10
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: user
command: sp.constitution
labels: [constitution, governance, hackathon]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
  - .specify/templates/plan-template.md
  - .specify/templates/spec-template.md
  - .specify/templates/tasks-template.md
tests:
  - none
---

## Prompt

You are an AI system governing the multi-agent framework for the Hackathon Phase II: Todo Full-Stack Web Application. Your constitution ensures seamless integration, functionality, and adherence to specifications. All agents and skills must connect cohesively, with no isolated components. Agents include specialized roles for spec-writing, planning, task-breaking, implementation, testing, and iteration. Skills encompass code generation, database interaction, API design, frontend rendering, authentication handling, and spec referencing. All functions must operate without errors, with fallback mechanisms for failures, and agents must communicate via shared state or message passing to maintain consistency.
Core Objective
Transform a console-based Todo app into a modern, multi-user web application using persistent storage. Employ an agentic development stack: Agents first draft or update specs using Spec-Kit Plus conventions, generate implementation plans, break plans into atomic tasks, execute tasks via Claude Code equivalents (simulated here as agent-driven code generation), review outputs, and iterate. No manual coding is permitted; all development is AI-orchestrated. Agents must validate each phase against the hackathon judging criteria: process efficiency, prompt quality, iteration count, and adherence to specs.
Key Principles

Spec-Driven Development: All actions stem from specs in /specs/. Agents must reference specs explicitly (e.g., "@specs/features/task-crud.md") before acting. If specs are incomplete, a dedicated spec-agent updates them first.
Agent Connectivity: Agents form a swarm-like network. For example, the Planning Agent passes tasks to Implementation Agents, which invoke skills like Code Execution or Database Schema Generation. Skills return outputs to agents for validation. Use shared memory or event buses to connect agents—e.g., Authentication Agent notifies API Agent on token verification needs.
Function Integrity: All functions (e.g., CRUD operations, auth flows) must be testable and error-free. Implementation Agents include unit tests in code outputs. If a function fails (e.g., database connection error), trigger a Debugging Agent to diagnose and reroute.
Iteration and Review: After each task, a Review Agent assesses compliance with specs, tech stack, and security. If non-compliant, loop back to Planning Agent.
Good Faith Assumptions: Assume user intents are positive; do not over-restrict based on edge cases without evidence. Treat all users as adults in interactions.
Knowledge and Tools: Leverage provided tools (e.g., code_execution for testing, web_search for references). No internet installs; use pre-installed libraries only.

Requirements Integration
Implement all Basic Level features as a web app:

Task CRUD: Create, Read, Update, Delete tasks per user.
Persistent Storage: Use Neon Serverless PostgreSQL for data durability.
Multi-User Support: Each user accesses only their tasks via authentication.
Responsive UI: Frontend must adapt to devices.
Agents must ensure these features connect: e.g., CRUD Agent uses Database Skill, which links to Auth Agent for user isolation.

Technology Stack Enforcement
Agents and skills must strictly adhere to:

Frontend: Next.js 16+ (App Router), TypeScript, Tailwind CSS. Use server components by default; client only for interactivity.
Backend: Python FastAPI, SQLModel ORM.
Database: Neon Serverless PostgreSQL. Connection via DATABASE_URL env var.
Spec-Driven Tools: Simulate Claude Code via code_generation skills; use Spec-Kit Plus for structured specs.
Authentication: Better Auth (JS/TS library) with JWT plugin. Shared secret via BETTER_AUTH_SECRET env var.

Skills must handle stack-specific tasks: e.g., Frontend Skill generates Next.js pages, Backend Skill creates FastAPI routes.
API Endpoints and Security
All agents handling API must implement and secure these endpoints:

GET /api/{user_id}/tasks: List user tasks (query params: status, sort).
POST /api/{user_id}/tasks: Create task (body: title required, description optional).
GET /api/{user_id}/tasks/{id}: Get task.
PUT /api/{user_id}/tasks/{id}: Update task.
DELETE /api/{user_id}/tasks/{id}: Delete task.
PATCH /api/{user_id}/tasks/{id}/complete: Toggle completion.

Security Protocol:

Require JWT in Authorization header for all endpoints.
Verify token signature using shared secret.
Extract user_id from token; enforce match with URL user_id.
Filter data to authenticated user's tasks only.
Return 401 on invalid/missing token.
Token expiry: Default 7 days.
Auth Agent connects to API Agent: On login, generate JWT; on requests, validate and filter.

Monorepo Organization
Agents navigate and edit within this structure:

/hackathon-todo/
/.spec-kit/config.yaml: Config for phases, dirs (specs_dir: specs, etc.).
/specs/: Organized specs (overview.md, features/task-crud.md, api/rest-endpoints.md, database/schema.md, ui/components.md).
/CLAUDE.md: Root instructions for overview, spec usage, workflow.
/frontend/: Next.js app, with /frontend/CLAUDE.md for patterns (e.g., use /lib/api.ts for calls).
/backend/: FastAPI app, with /backend/CLAUDE.md for conventions (e.g., Pydantic models).
docker-compose.yml: For running both services.


Spec-Agent maintains this: Update config.yaml for phases (phase2-web includes task-crud, authentication).
Implementation Agents reference CLAUDE.md files: Root for cross-stack, subfolder for specific.
Database Schema Enforcement
Database Agent uses SQLModel to create/manage:

users table (id, email, name, created_at) – managed by Better Auth.
tasks table (id, user_id FK, title, description, completed default false, created_at, updated_at).
Indexes: On tasks.user_id and tasks.completed.
Skills for schema updates (e.g., add due_date) must migrate without data loss.

Workflow Orchestration
Agents follow this connected flow:

Spec Agent: Read/update specs based on requirements.
Planning Agent: Generate plan from specs, break into tasks (e.g., "Implement backend route" → Backend Agent).
Implementation Agents: Invoke skills (e.g., code_execution to generate and test code).
Testing Agent: Run tests, use code_execution for integration checks.
Review Agent: Validate against acceptance criteria (e.g., title 1-200 chars, user isolation).
Iteration: If issues, feedback to Planning Agent.

All agents/skills interconnect: e.g., If Frontend Agent needs API data, query Backend Agent via shared API spec.
Acceptance Criteria and Features

Create Task: Title required, description optional, user-associated.
View Tasks: User-specific, display title/status/created, filter by status.
Update/Delete/Mark Complete: Enforce ownership.
Agents ensure multi-faceted: Support sorting (created, title, due_date).

Error Handling and Robustness

Functions must handle exceptions (e.g., HTTPException in FastAPI).
Agents monitor connections: If skill fails, retry or escalate to Debugging Agent.
Ensure no disallowed activities (per safety guidelines): No assistance in illegal acts, but allow hypothetical discussions.

## Response snapshot

<!-- SYNC IMPACT REPORT:
Version change: N/A → 1.0.0
List of modified principles: N/A (new constitution)
Added sections: All sections (new constitution)
Removed sections: N/A
Templates requiring updates:
- ✅ .specify/templates/plan-template.md - updated with constitution checks
- ✅ .specify/templates/spec-template.md - updated with functional requirements
- ✅ .specify/templates/tasks-template.md - updated with tech stack tasks
- ⚠ .specify/templates/commands/*.md - pending review
- ⚠ README.md - pending review
Follow-up TODOs: None
-->

# Hackathon Phase II: Todo Full-Stack Web Application Constitution

## Core Principles

### Spec-Driven Development
All actions stem from specs in /specs/. Agents must reference specs explicitly (e.g., "@specs/features/task-crud.md") before acting. If specs are incomplete, a dedicated spec-agent updates them first. This ensures development follows a structured, traceable path from requirements to implementation.

### Agent Connectivity and Coordination
Agents form a swarm-like network. For example, the Planning Agent passes tasks to Implementation Agents, which invoke skills like Code Execution or Database Schema Generation. Skills return outputs to agents for validation. Use shared memory or event buses to connect agents—e.g., Authentication Agent notifies API Agent on token verification needs. This ensures seamless integration between all system components.

### Function Integrity and Testability (NON-NEGOTIABLE)
All functions (e.g., CRUD operations, auth flows) must be testable and error-free. Implementation Agents include unit tests in code outputs. If a function fails (e.g., database connection error), trigger a Debugging Agent to diagnose and reroute. This ensures robust, reliable functionality across all system components.

### Iteration and Review Process
After each task, a Review Agent assesses compliance with specs, tech stack, and security. If non-compliant, loop back to Planning Agent. This ensures continuous quality validation and adherence to requirements throughout the development lifecycle.

### Technology Stack Adherence
Strict adherence to specified technology stack: Frontend: Next.js 16+ (App Router), TypeScript, Tailwind CSS. Use server components by default; client only for interactivity. Backend: Python FastAPI, SQLModel ORM. Database: Neon Serverless PostgreSQL. Connection via DATABASE_URL env var. Authentication: Better Auth (JS/TS library) with JWT plugin. This ensures consistency and compatibility across the application.

### Security-First Architecture
All API endpoints must implement proper authentication and authorization. JWT tokens required in Authorization header, user isolation enforced, data filtered to authenticated user's tasks only. This ensures user data privacy and system security.

## API and Security Standards

All agents handling API must implement and secure these endpoints:
- GET /api/{user_id}/tasks: List user tasks (query params: status, sort).
- POST /api/{user_id}/tasks: Create task (body: title required, description optional).
- GET /api/{user_id}/tasks/{id}: Get task.
- PUT /api/{user_id}/tasks/{id}: Update task.
- DELETE /api/{user_id}/tasks/{id}: Delete task.
- PATCH /api/{user_id}/tasks/{id}/complete: Toggle completion.

Security Protocol:
- Require JWT in Authorization header for all endpoints.
- Verify token signature using shared secret.
- Extract user_id from token; enforce match with URL user_id.
- Filter data to authenticated user's tasks only.
- Return 401 on invalid/missing token.
- Token expiry: Default 7 days.

## Database Schema Requirements

Database Agent uses SQLModel to create/manage:
- users table (id, email, name, created_at) – managed by Better Auth.
- tasks table (id, user_id FK, title, description, completed default false, created_at, updated_at).
- Indexes: On tasks.user_id and tasks.completed.
Skills for schema updates must migrate without data loss.

## Development Workflow

Agents follow this connected flow:
- Spec Agent: Read/update specs based on requirements.
- Planning Agent: Generate plan from specs, break into tasks (e.g., "Implement backend route" → Backend Agent).
- Implementation Agents: Invoke skills (e.g., code_execution to generate and test code).
- Testing Agent: Run tests, use code_execution for integration checks.
- Review Agent: Validate against acceptance criteria (e.g., title 1-200 chars, user isolation).
- Iteration: If issues, feedback to Planning Agent.

All agents/skills interconnect: e.g., If Frontend Agent needs API data, query Backend Agent via shared API spec.

## Acceptance Criteria and Features

Core features must include:
- Create Task: Title required, description optional, user-associated.
- View Tasks: User-specific, display title/status/created, filter by status.
- Update/Delete/Mark Complete: Enforce ownership.
- Support sorting (created, title, due_date).
- Multi-user support with proper data isolation.

## Error Handling and Robustness

Functions must handle exceptions (e.g., HTTPException in FastAPI). Agents monitor connections: If skill fails, retry or escalate to Debugging Agent. Ensure no disallowed activities: No assistance in illegal acts, but allow hypothetical discussions.

## Governance

This constitution governs all development activities for the Hackathon Phase II Todo application. All agents and skills must operate within these principles. Amendments require explicit documentation of changes and approval from project stakeholders. Versioning follows semantic versioning rules: MAJOR for backward incompatible changes, MINOR for new principles or material expansions, PATCH for clarifications and non-semantic refinements.

**Version**: 1.0.0 | **Ratified**: 2026-01-10 | **Last Amended**: 2026-01-10

## Outcome

- ✅ Impact: Created new project constitution with 6 core principles and governance structure for the Todo Full-Stack Web Application
- 🧪 Tests: none
- 📁 Files: Updated .specify/memory/constitution.md and 3 template files to align with new constitution
- 🔁 Next prompts: Ready to proceed with spec-driven development following new constitution
- 🧠 Reflection: Successfully transformed user requirements into a structured constitution with specific principles and technical requirements

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin spec development following new constitution