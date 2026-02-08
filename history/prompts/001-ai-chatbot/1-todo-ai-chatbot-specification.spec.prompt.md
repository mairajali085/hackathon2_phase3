---
id: 3
title: todo-ai-chatbot-specification
stage: spec
date: 2026-01-28
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-ai-chatbot
branch: 001-ai-chatbot
user: user
command: sp.specify
labels: [ai-chatbot, mcp-tools, cohere, todo, natural-language]
links:
  spec: specs/001-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-ai-chatbot/spec.md
  - specs/001-ai-chatbot/checklists/requirements.md
tests:
  - none
---

## Prompt

You are in the SP.Specify phase of the Agentic Dev Stack.

Your task is to SPECIFY the complete functional and technical design
for Phase III: Todo AI Chatbot, based strictly on the Constitution.

Do NOT generate code.
Do NOT generate plans or tasks.
Only specify WHAT the system must do.

────────────────────────────────────────────
1. SYSTEM OVERVIEW
────────────────────────────────────────────

Specify an AI-powered Todo Chatbot that integrates into an existing
Todo Full-Stack Web Application.

The chatbot must:
- Operate via natural language
- Control all todo features (CRUD + status)
- Work per authenticated user
- Persist all state in the database
- Be fully stateless at the server level

The chatbot is an extension of the existing backend,
not a replacement.

────────────────────────────────────────────
2. EXISTING BACKEND CONSTRAINTS
────────────────────────────────────────────

Specify the system such that:

- The existing FastAPI backend from Phase II is reused
- No new backend architecture is introduced
- No duplicate APIs are created
- Authentication remains unchanged (Better Auth)

The chatbot must integrate into the same backend codebase.

────────────────────────────────────────────
3. AI FRAMEWORK & MODEL SPECIFICATION
────────────────────────────────────────────

Specify that:

- The OpenAI Agents SDK is used for agent orchestration
- Agent execution uses Agent + Runner
- Tool calling uses function_tool abstractions

Model Provider Rules:
- Cohere is the ONLY LLM provider
- Cohere API key is used via environment variables
- The OpenAI Agents SDK must be configured to use Cohere
  instead of Gemini or OpenAI-hosted models
- Gemini must NOT be used anywhere

The SDK integration must preserve:
- Agent behavior
- Tool calling semantics
- Runner execution flow

────────────────────────────────────────────
4. AGENT SPECIFICATION
────────────────────────────────────────────

Specify a primary agent called:

- TodoChatAgent

The agent must:
- Understand natural language todo commands
- Select correct MCP tools
- Chain tools when required
- Generate friendly confirmations
- Handle errors gracefully

The agent must NOT:
- Access the database directly
- Store memory
- Guess task IDs
- Bypass MCP tools

────────────────────────────────────────────
5. SKILLS SPECIFICATION
────────────────────────────────────────────

Specify the following skills for TodoChatAgent:

- AddTaskSkill
- ListTasksSkill
- CompleteTaskSkill
- DeleteTaskSkill
- UpdateTaskSkill
- UserInfoSkill

Each skill must:
- Trigger from natural language intent
- Use exactly one MCP tool (except UserInfoSkill)
- Never perform direct database access
- Confirm actions to the user

────────────────────────────────────────────
6. MCP SERVER & TOOLS SPECIFICATION
────────────────────────────────────────────

Specify an MCP Server built using the Official MCP SDK.

The MCP server must expose these tools:

- add_task
- list_tasks
- complete_task
- delete_task
- update_task

Each tool must:
- Be stateless
- Require user_id
- Persist changes to PostgreSQL
- Isolate user data strictly

────────────────────────────────────────────
7. CHAT API SPECIFICATION
────────────────────────────────────────────

Specify a stateless chat endpoint:

POST /api/{user_id}/chat

Behavior:
- Load conversation history from database
- Append new user message
- Run TodoChatAgent with MCP tools
- Store assistant response
- Return response and tool calls

conversation_id:
- Optional in request
- Created if missing
- Always returned

────────────────────────────────────────────
8. CONVERSATION & STATE SPECIFICATION
────────────────────────────────────────────

Specify database-backed conversation management:

Models:
- Conversation
- Message

Rules:
- Server holds NO memory
- Every request reconstructs context from DB
- Conversations resume after restart

────────────────────────────────────────────
9. FRONTEND CHATBOT SPECIFICATION
────────────────────────────────────────────

Specify frontend behavior:

- Chatbot UI built using OpenAI ChatKit
- A chatbot icon is visible in the UI
- Clicking the icon opens the chat panel
- Messages are sent to the backend chat endpoint
- Responses render with tool action confirmations

Frontend does NOT:
- Call MCP directly
- Manage conversation state locally
- Handle authentication logic

────────────────────────────────────────────
10. ERROR HANDLING & UX SPECIFICATION
────────────────────────────────────────────

Specify that the chatbot must:

- Respond politely on errors
- Explain issues in simple language
- Suggest corrective actions
- Never expose stack traces or internal logic

────────────────────────────────────────────
11. DELIVERABLE SPECIFICATION
────────────────────────────────────────────

Specify deliverables:

- Backend integration using FastAPI + Agents SDK
- MCP server using Official MCP SDK
- Cohere-based LLM integration
- ChatKit frontend with chatbot icon
- Database-backed stateless chat
- Complete documentation

All specifications MUST comply with the Constitution.

## Response snapshot

Successfully created the Todo AI Chatbot specification based on the Constitution requirements. The specification includes:

1. Comprehensive user scenarios prioritized by importance (Natural Language Todo Management, Chat Interface Integration, Conversation Continuity)
2. Functional requirements covering all aspects of the system (AI integration, MCP tools, database persistence, stateless architecture, etc.)
3. Key entities (Conversation, Message, TodoChatAgent)
4. Measurable success criteria (accuracy, response time, user completion rates, etc.)
5. Edge cases for error handling and system resilience

The specification adheres to all constitutional requirements:
- Uses OpenAI Agents SDK with Cohere as LLM provider
- Implements MCP tools for database operations
- Maintains stateless architecture with database-backed persistence
- Integrates with existing backend without duplicating APIs
- Preserves existing authentication system
- Includes proper error handling and user experience considerations

A requirements checklist was also created to validate the specification quality before proceeding to the planning phase.

## Outcome

- ✅ Impact: Created comprehensive specification for Todo AI Chatbot with MCP tools and Cohere integration, following all constitutional requirements
- 🧪 Tests: none
- 📁 Files: Created spec.md and requirements checklist in specs/001-ai-chatbot/
- 🔁 Next prompts: Ready to proceed with planning phase using /sp.plan or clarification using /sp.clarify
- 🧠 Reflection: Successfully translated complex constitutional requirements into clear, testable user scenarios and functional requirements

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin planning phase to implement the specified features