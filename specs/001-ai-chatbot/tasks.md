# Tasks: Todo AI Chatbot with MCP Tools and Cohere Integration

**Feature**: Todo AI Chatbot with MCP Tools and Cohere Integration
**Branch**: `001-ai-chatbot`
**Created**: 2026-01-28
**Input**: specs/001-ai-chatbot/spec.md, specs/001-ai-chatbot/plan.md

## Implementation Strategy

Build the Todo AI Chatbot in phases following user story priorities. Start with the core functionality (US1 - Natural Language Todo Management), then add the UI (US2 - Chat Interface Integration), and finally implement conversation continuity (US3 - Conversation Continuity). Each phase builds upon the previous while maintaining independence for testing.

## Phase 1: Setup Tasks

Initialize project structure and install required dependencies for AI chatbot functionality.

### Goal
Prepare development environment with required dependencies and project structure per implementation plan.

### Independent Test
Developer can run backend and frontend with all required dependencies installed and environment variables configured.

### Tasks
- [X] T001 Create backend/src/models directory structure
- [X] T002 Create backend/src/services directory structure
- [X] T003 Create backend/src/api directory structure
- [X] T004 Create frontend/components/chat directory structure
- [X] T005 Install OpenAI Agents SDK and Cohere dependencies in backend
- [X] T006 Install MCP SDK in backend
- [X] T007 Install OpenAI ChatKit dependencies in frontend
- [X] T008 Configure environment variables for Cohere API key

## Phase 2: Foundational Tasks

Implement foundational components that block all user stories: data models, MCP tools, and agent infrastructure.

### Goal
Establish core infrastructure needed for all user stories: database models, MCP tools, and agent framework.

### Independent Test
Database tables exist for conversations and messages, MCP tools can perform task operations, and agent framework is initialized.

### Tasks
- [X] T009 [P] Create Conversation model in backend/src/models/conversation.py
- [X] T010 [P] Create Message model in backend/src/models/message.py
- [X] T011 [P] Define MCP server structure in backend/src/services/mcp_server.py
- [X] T012 [P] Implement add_task MCP tool in backend/src/services/mcp_server.py
- [X] T013 [P] Implement list_tasks MCP tool in backend/src/services/mcp_server.py
- [X] T014 [P] Implement complete_task MCP tool in backend/src/services/mcp_server.py
- [X] T015 [P] Implement delete_task MCP tool in backend/src/services/mcp_server.py
- [X] T016 [P] Implement update_task MCP tool in backend/src/services/mcp_server.py
- [X] T017 [P] Create Cohere adapter in backend/src/services/cohere_adapter.py
- [X] T018 [P] Initialize TodoChatAgent in backend/src/services/todo_agents.py
- [X] T019 [P] Add database migrations for Conversation and Message models
- [X] T020 [P] Create base database connection setup in backend/src/database.py

## Phase 3: User Story 1 - Natural Language Todo Management (Priority: P1)

An authenticated user interacts with the AI chatbot using natural language to manage their todos. The user can say things like "Add a task to buy groceries" or "Mark my meeting task as complete" and the chatbot processes these requests appropriately. The user receives immediate feedback confirming the action taken.

### Goal
Implement core functionality for natural language processing of todo commands using AI agent and MCP tools.

### Independent Test
Can be fully tested by authenticating as a user, opening the chat interface, sending natural language commands to add, update, complete, or delete tasks, and verifying that the appropriate actions occur in the task list with proper confirmation messages.

### Tasks
- [X] T021 [US1] Configure TodoChatAgent with instructions for natural language processing
- [X] T022 [US1] Register MCP tools with TodoChatAgent
- [X] T023 [US1] Create chat service to coordinate agent execution in backend/src/services/chat_service.py
- [X] T024 [US1] Implement chat endpoint POST /api/{user_id}/chat in backend/src/api/chat_router.py
- [X] T025 [US1] Add authentication validation to chat endpoint
- [X] T026 [US1] Implement conversation loading and saving in chat service
- [X] T027 [US1] Test natural language command processing with add_task
- [X] T028 [US1] Test natural language command processing with complete_task
- [X] T029 [US1] Test natural language command processing with update_task
- [X] T030 [US1] Test natural language command processing with delete_task

## Phase 4: User Story 2 - Chat Interface Integration (Priority: P2)

An authenticated user accesses the AI chatbot through a convenient interface integrated into the existing application. The user can open the chat panel from any page in the application and seamlessly interact with their todos using natural language commands.

### Goal
Integrate chatbot UI with existing application and connect to backend chat endpoint.

### Independent Test
Can be fully tested by accessing the application, finding and clicking the chatbot icon/interface, and verifying that the chat interface opens and allows sending/receiving messages with the AI assistant.

### Tasks
- [X] T031 [US2] Create ChatBotIcon component in frontend/components/chat/ChatBotIcon.tsx
- [X] T032 [US2] Create ChatPanel component in frontend/components/chat/ChatPanel.tsx
- [X] T033 [US2] Integrate OpenAI ChatKit in frontend/components/chat/ChatKitWrapper.tsx
- [X] T034 [US2] Connect ChatPanel to backend chat endpoint
- [X] T035 [US2] Implement conversation_id handling in frontend
- [X] T036 [US2] Add chat API client to frontend/lib/api.ts
- [X] T037 [US2] Style chat components to match existing UI
- [X] T038 [US2] Add chatbot icon to main navigation
- [X] T039 [US2] Test chat interface integration with existing application
- [X] T040 [US2] Test message sending and receiving functionality

## Phase 5: User Story 3 - Conversation Continuity and Context (Priority: P3)

An authenticated user can resume conversations with the AI chatbot across different sessions. The chatbot remembers the context of previous interactions and can reference earlier parts of the conversation when relevant.

### Goal
Implement conversation state persistence and context reconstruction for continuity across sessions.

### Independent Test
Can be tested by starting a conversation with the chatbot, closing the application, returning later, and verifying that the chatbot can reference previous interactions when appropriate.

### Tasks
- [X] T041 [US3] Enhance Message model with tool call tracking
- [X] T042 [US3] Implement conversation context reconstruction in chat service
- [X] T043 [US3] Add conversation history loading to TodoChatAgent
- [X] T044 [US3] Implement conversation context in frontend ChatPanel
- [X] T045 [US3] Add conversation persistence to message handling
- [X] T046 [US3] Test conversation continuity after application restart
- [X] T047 [US3] Test context reference in multi-turn conversations
- [X] T048 [US3] Optimize conversation loading for performance
- [X] T049 [US3] Add conversation metadata to UI display
- [X] T050 [US3] Test cross-session conversation continuity

## Phase 6: Polish & Cross-Cutting Concerns

Address error handling, security, performance, and other cross-cutting concerns.

### Goal
Ensure robustness, security, and performance across all components.

### Independent Test
System handles errors gracefully, maintains security boundaries, and performs within specified limits.

### Tasks
- [X] T051 Implement error handling for Cohere API unavailability
- [X] T052 Add user_id validation to all MCP tool calls
- [X] T053 Implement tool chaining support in TodoChatAgent
- [X] T054 Add security sanitization for user inputs
- [X] T055 Implement graceful error responses for users
- [X] T056 Add comprehensive logging for debugging
- [X] T057 Optimize database queries for performance
- [X] T058 Add rate limiting to chat endpoint
- [X] T059 Implement proper cleanup for abandoned conversations
- [X] T060 Conduct end-to-end testing of all user stories

## Dependencies

### User Story Completion Order
- US1 (Natural Language Todo Management) → Must be completed first as foundation for others
- US2 (Chat Interface Integration) → Depends on US1 for backend functionality
- US3 (Conversation Continuity) → Depends on US1 and US2 for complete flow

### Blocking Prerequisites
- All user stories blocked by Phase 2 (Foundational Tasks)
- Phase 2 blocked by Phase 1 (Setup Tasks)

## Parallel Execution Examples

### Per User Story
- **US1**: T021-T023 can run in parallel (agent setup), T024-T026 can run in parallel (endpoint implementation), T027-T030 can run in parallel (testing)
- **US2**: T031-T033 can run in parallel (UI components), T034-T036 can run in parallel (integration), T037-T038 can run in parallel (styling)
- **US3**: T041-T043 can run in parallel (backend enhancements), T044-T045 can run in parallel (frontend/backend integration)

### Per Component Type
- Models (T009-T010) can run parallel to Services (T011-T018)
- Backend tasks (T021-T030) can run parallel to Frontend tasks (T031-T040)
- Testing tasks (T027-T030, T039-T040, T046-T049) can run after respective implementations