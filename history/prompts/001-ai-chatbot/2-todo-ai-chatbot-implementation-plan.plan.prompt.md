---
id: 4
title: todo-ai-chatbot-implementation-plan
stage: plan
date: 2026-01-28
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-ai-chatbot
branch: 001-ai-chatbot
user: user
command: sp.plan
labels: [ai-chatbot, mcp-tools, cohere, implementation-plan, architecture]
links:
  spec: specs/001-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-ai-chatbot/plan.md
  - specs/001-ai-chatbot/research.md
  - specs/001-ai-chatbot/data-model.md
  - specs/001-ai-chatbot/quickstart.md
  - specs/001-ai-chatbot/contracts/chat-api.yaml
tests:
  - none
---

## Prompt

You are in the SP.Plan phase of the Agentic Dev Stack.

Your task is to produce a clear, ordered, high-level implementation plan
for Phase III: Todo AI Chatbot, strictly based on the approved Specification
and Constitution.

Do NOT write code.
Do NOT create tasks or subtasks.
Do NOT invent new requirements.

The plan must describe HOW the system will be built,
not WHAT it is.

────────────────────────────────────────────
1. PLANNING OBJECTIVE
────────────────────────────────────────────

Create a step-by-step execution plan that transforms the approved
SP.Specify output into a working system.

The plan must ensure:
- Full integration with the existing Phase II backend
- Stateless architecture
- Correct Cohere-based AI integration
- Proper MCP tool usage
- Frontend chatbot integration

────────────────────────────────────────────
2. PLANNING CONSTRAINTS
────────────────────────────────────────────

The plan MUST:

- Follow the Constitution exactly
- Respect existing backend structure
- Avoid re-architecting or refactoring Phase II
- Use the OpenAI Agents SDK with Cohere
- Use the Official MCP SDK

The plan MUST NOT:

- Introduce manual coding decisions
- Add new APIs beyond the specified chat endpoint
- Change authentication logic
- Store state in memory

────────────────────────────────────────────
3. BACKEND INTEGRATION PLAN
────────────────────────────────────────────

Describe how to:

1. Extend the existing FastAPI backend to add the chat endpoint.
2. Inject authenticated user context into each chat request.
3. Load and persist conversation history using the database.
4. Initialize and configure the OpenAI Agents SDK.
5. Configure the Agents SDK to use Cohere as the LLM provider.
6. Register MCP tools and connect them to the agent.
7. Execute the agent via Runner for each request.

────────────────────────────────────────────
4. MCP SERVER IMPLEMENTATION PLAN
────────────────────────────────────────────

Describe how to:

1. Set up the MCP server using the Official MCP SDK.
2. Define stateless MCP tools for task operations.
3. Validate user_id on every tool invocation.
4. Persist task changes using SQLModel and PostgreSQL.
5. Return structured responses for agent consumption.

────────────────────────────────────────────
5. AGENT & SKILLS EXECUTION PLAN
────────────────────────────────────────────

Describe how to:

1. Initialize TodoChatAgent with:
   - Instructions
   - Skills
   - MCP tools
2. Configure model settings for deterministic tool usage.
3. Handle tool chaining and ambiguous intents.
4. Generate user-friendly confirmations and error messages.

────────────────────────────────────────────
6. CONVERSATION STATE MANAGEMENT PLAN
────────────────────────────────────────────

Describe how to:

1. Create or retrieve conversations per request.
2. Store user and assistant messages.
3. Reconstruct context for each stateless request.
4. Resume conversations after server restarts.

────────────────────────────────────────────
7. FRONTEND INTEGRATION PLAN
────────────────────────────────────────────

Describe how to:

1. Add a chatbot icon to the existing frontend UI.
2. Initialize ChatKit for the chatbot interface.
3. Connect the chat UI to the backend chat endpoint.
4. Handle conversation_id on the client side.
5. Render assistant responses and confirmations.

────────────────────────────────────────────
8. ERROR HANDLING & RESILIENCE PLAN
────────────────────────────────────────────

Describe how to:

1. Handle MCP tool errors gracefully.
2. Prevent data leaks or cross-user access.
3. Recover from partial failures.
4. Maintain consistent UX during errors.

────────────────────────────────────────────
9. VALIDATION & COMPLETION PLAN
────────────────────────────────────────────

Describe how to:

1. Validate all natural language commands.
2. Verify tool invocation correctness.
3. Ensure stateless behavior.
4. Confirm Cohere is the only LLM provider used.
5. Confirm all Constitution rules are satisfied.

────────────────────────────────────────────
10. FINAL OUTPUT EXPECTATION
────────────────────────────────────────────

The plan must result in:

- A fully functional Todo AI Chatbot
- Cohere-powered AI via OpenAI Agents SDK
- MCP-based task management
- Stateless, scalable backend
- Integrated ChatKit frontend

The plan should be clear, ordered, and implementation-ready.

Do not include anything outside the plan.

## Response snapshot

Successfully created a comprehensive implementation plan for the Todo AI Chatbot with MCP Tools and Cohere Integration. The plan includes:

1. Technical Context: Detailed technical specifications including language versions, dependencies, storage, testing, platform, performance goals, constraints, and scale requirements

2. Constitution Check: Verified compliance with all constitutional requirements including spec-driven development, technology stack adherence, function integrity, security-first architecture, and agent connectivity

3. Project Structure: Defined both documentation and source code structure with specific files and components for backend and frontend integration

4. Research Summary: Documented key decisions including OpenAI Agents SDK with Cohere integration, MCP tools architecture, stateless conversation management, and existing backend integration

5. Data Model: Specified entities (Conversation, Message, TodoChatAgent) with fields, relationships, validation rules, and state transitions

6. Quickstart Guide: Provided comprehensive setup instructions including prerequisites, environment configuration, database initialization, and development workflow

7. API Contract: Created OpenAPI specification for the chat endpoint with detailed request/response schemas and error handling

All components were designed to comply with constitutional requirements while extending the existing Phase II backend without re-architecting.

## Outcome

- ✅ Impact: Created complete implementation plan for Todo AI Chatbot with MCP tools and Cohere integration, following all constitutional requirements
- 🧪 Tests: none
- 📁 Files: Created plan.md, research.md, data-model.md, quickstart.md, and contracts/chat-api.yaml in specs/001-ai-chatbot/
- 🔁 Next prompts: Ready to proceed with task generation using /sp.tasks
- 🧠 Reflection: Successfully translated specification into detailed implementation plan with all required components and constitutional compliance

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Generate tasks using /sp.tasks to implement the planned features