# Implementation Plan: Todo AI Chatbot with MCP Tools and Cohere Integration

**Branch**: `001-ai-chatbot` | **Date**: 2026-01-28 | **Spec**: specs/001-ai-chatbot/spec.md
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a Todo AI Chatbot that integrates with the existing Todo Full-Stack Web Application using OpenAI Agents SDK, Cohere as the LLM provider, MCP tools for database operations, and maintains stateless architecture with database-backed conversation persistence. The system will extend the existing FastAPI backend to add chat functionality while preserving all existing features.

## Technical Context

**Language/Version**: Python 3.11, TypeScript 5.x
**Primary Dependencies**: FastAPI, SQLModel ORM, OpenAI Agents SDK, Cohere, MCP SDK, Next.js 16+
**Storage**: PostgreSQL (Neon Serverless) via SQLModel ORM
**Testing**: pytest for backend, Jest for frontend
**Target Platform**: Linux server (backend), Web browsers (frontend)
**Project Type**: Web (backend + frontend)
**Performance Goals**: <3 seconds response time for typical natural language commands, 95% accuracy in command interpretation
**Constraints**: Stateless architecture, user data isolation, no in-memory session storage, all state persisted in database
**Scale/Scope**: Per-user authentication and data isolation, multi-user support with existing Phase II functionality preserved

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Spec-Driven Development**: Verify that all actions stem from specs in /specs/ and agents reference specs explicitly (e.g., "@specs/features/task-crud.md") before acting. ✓
**Technology Stack Adherence**: Verify strict adherence to specified technology stack: Frontend: Next.js 16+ (App Router), TypeScript, Tailwind CSS; Backend: Python FastAPI, SQLModel ORM; Database: Neon Serverless PostgreSQL. ✓
**Function Integrity**: Verify that all functions (e.g., CRUD operations, auth flows) are testable and error-free with unit tests included. ✓
**Security-First Architecture**: Verify all API endpoints implement proper authentication and authorization with JWT tokens required in Authorization header. ✓
**Agent Connectivity**: Verify that agents form a swarm-like network with proper communication between components. ✓

Additionally checked:
**Stateless Architecture**: Backend must remain stateless with no in-memory session storage. ✓
**Database Persistence**: All state (conversations, messages) must be persisted in database. ✓
**MCP Tool Compliance**: All database operations must go through MCP tools. ✓
**Cohere Integration**: Only Cohere must be used as LLM provider via OpenAI Agents SDK. ✓
**Existing Backend Integration**: Must reuse existing FastAPI backend without re-architecting. ✓
**Authentication Preservation**: Must use existing Better Auth system. ✓

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-chatbot/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── conversation.py      # Conversation entity
│   │   ├── message.py           # Message entity
│   │   └── base.py              # Base model
│   ├── services/
│   │   ├── chat_service.py      # Chat endpoint logic
│   │   ├── mcp_server.py        # MCP server implementation
│   │   ├── todo_agents.py       # TodoChatAgent implementation
│   │   └── cohore_adapter.py    # Cohere integration
│   ├── api/
│   │   ├── chat_router.py       # Chat endpoint
│   │   └── deps.py              # Dependencies
│   └── main.py                  # App entry point
└── tests/
    ├── unit/
    ├── integration/
    └── contract/

frontend/
├── components/
│   ├── chat/
│   │   ├── ChatBotIcon.tsx      # Chatbot icon component
│   │   ├── ChatPanel.tsx        # Chat panel UI
│   │   └── ChatKitWrapper.tsx   # OpenAI ChatKit integration
│   └── ...
└── lib/
    └── api.ts                   # API client with chat endpoint
```

**Structure Decision**: Selected web application structure with backend API extending existing FastAPI implementation and frontend components adding chatbot UI to existing Next.js application. This preserves existing architecture while adding new functionality as required by the specification.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
|           |            |                                     |