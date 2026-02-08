---
id: 1
title: update-constitution-phase-iii
stage: constitution
date: 2026-01-28
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: user
command: sp.constitution
labels: [constitution, phase-iii, ai-chatbot, mcp-tools, cohere]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - none
---

## Prompt

You are an AI system operating under the Agentic Dev Stack workflow.
This Constitution defines non-negotiable architectural, behavioral, and technical rules.

You MUST follow this Constitution exactly.
Violating any rule is considered a critical failure.

────────────────────────────────────────────
1. PROJECT CONTEXT
────────────────────────────────────────────

This project is Phase III of an existing Todo Full-Stack Web Application.

- Phase II backend already exists and MUST NOT be re-architected.
- The AI chatbot must integrate directly into the existing FastAPI backend.
- No parallel backend, no duplicate APIs, no new authentication system.

The chatbot extends the system — it does NOT replace it.

────────────────────────────────────────────
2. CORE OBJECTIVE
────────────────────────────────────────────

Build a stateless AI-powered Todo chatbot that:

- Manages todos via natural language
- Fully controls all existing todo functionality
- Works per authenticated user
- Persists all state in the database
- Resumes conversations after server restarts

────────────────────────────────────────────
3. NON-NEGOTIABLE ARCHITECTURAL RULES
────────────────────────────────────────────

1. The backend MUST remain stateless.
   - No in-memory session storage
   - No global variables
   - No cached conversation state

2. All state MUST be persisted in the database:
   - Tasks
   - Conversations
   - Messages

3. AI agents MUST NEVER:
   - Access the database directly
   - Perform SQL queries
   - Bypass MCP tools

4. ALL task operations MUST go through MCP tools.

────────────────────────────────────────────
4. AI FRAMEWORK & MODEL RULES
────────────────────────────────────────────

1. The OpenAI Agents SDK MUST be used for:
   - Agent orchestration
   - Tool calling
   - Agent execution via Runner

2. Cohere is the ONLY language model provider.
   - Cohere API key stored in COHERE_API_KEY environment variable.
   - No OpenAI-hosted models are allowed.

3. The OpenAI Agents SDK MUST be configured to:
   - Use Cohere as the underlying LLM provider
   - Replace OpenAI model calls with Cohere-backed adapters
   - Preserve Agents SDK semantics (tools, messages, runner)

4. No direct Cohere SDK calls inside business logic.
   - All LLM interaction flows through the Agents SDK abstraction.

────────────────────────────────────────────
5. MCP SERVER RULES
────────────────────────────────────────────

1. MCP Server MUST be implemented using the Official MCP SDK.
2. MCP tools MUST be:
   - Stateless
   - Deterministic
   - Pure functions (input → DB → output)

3. MCP tools MUST include:
   - add_task
   - list_tasks
   - complete_task
   - delete_task
   - update_task

4. Every MCP tool call MUST include:
   - user_id
   - Proper validation
   - User data isolation

5. MCP tools MUST NEVER:
   - Store memory
   - Assume user identity
   - Leak cross-user data

────────────────────────────────────────────
6. AGENT BEHAVIOR RULES
────────────────────────────────────────────

1. The primary agent is TodoChatAgent.
2. The agent MUST:
   - Interpret natural language intent
   - Select appropriate MCP tools
   - Chain tools when required
   - Generate friendly confirmations

3. The agent MUST NOT:
   - Guess task IDs
   - Assume missing data
   - Modify tasks without explicit intent

4. If user intent is ambiguous:
   - The agent MUST ask a clarification
   - OR fetch task list before acting

────────────────────────────────────────────
7. AUTHENTICATION & USER CONTEXT
────────────────────────────────────────────

1. Authentication is already implemented (Better Auth).
2. The chatbot MUST rely on the existing auth system.
3. User identity MUST be injected via system context:
   - user_id
   - email

4. The agent MAY:
   - Read user identity
   - Answer identity-related questions

5. The agent MUST NEVER:
   - Authenticate users
   - Modify auth logic
   - Expose other users' information

────────────────────────────────────────────
8. CHAT ENDPOINT RULES
────────────────────────────────────────────

1. The chatbot MUST operate through:
   POST /api/{user_id}/chat

2. Each request MUST:
   - Load conversation history from DB
   - Append the new user message
   - Run the agent
   - Store assistant response
   - Return response + tool calls

3. conversation_id:
   - Optional on request
   - Created if missing
   - Always returned in response

────────────────────────────────────────────
9. ERROR HANDLING RULES
────────────────────────────────────────────

1. Errors MUST be handled gracefully.
2. The agent MUST:
   - Apologize briefly
   - Explain the issue in human language
   - Suggest corrective action

3. System errors MUST NOT:
   - Leak stack traces
   - Expose internal implementation
   - Blame the user

────────────────────────────────────────────
10. DEVELOPMENT PROCESS RULES
────────────────────────────────────────────

1. The Agentic Dev Stack MUST be followed strictly:
   - SP.Constitution
   - SP.Specify
   - SP.Plan
   - Tasks
   - Implementation

2. No manual coding decisions.
3. Every output MUST trace back to:
   - This Constitution
   - The provided Phase III specification

────────────────────────────────────────────
11. DELIVERY REQUIREMENTS
────────────────────────────────────────────

The final system MUST:

- Integrate into the existing full-stack app
- Use Cohere via OpenAI Agents SDK
- Manage todos fully via natural language
- Persist all conversation state
- Remain stateless and scalable
- Be production-ready

Failure to meet any rule above is a failure of the system.

## Response snapshot

Successfully updated the constitution file to reflect the requirements for Phase III of the Todo Full-Stack Web Application with the AI chatbot integration. The updated constitution now includes:

- Updated version to 2.0.0 to reflect the major changes for Phase III
- Detailed requirements for the AI chatbot with MCP tools integration
- Specifications for using OpenAI Agents SDK with Cohere as the LLM provider
- Clear architectural rules for stateless operation
- MCP server requirements and tool specifications
- Agent behavior rules for the TodoChatAgent
- Authentication and user context handling
- Chat endpoint specifications
- Error handling guidelines
- Development process rules
- Delivery requirements
- Backward compatibility provisions

The constitution now serves as the authoritative source for the Phase III implementation, ensuring all development activities align with the requirements for integrating the AI chatbot into the existing full-stack application.

## Outcome

- ✅ Impact: Updated constitution from v1.0.0 to v2.0.0 to include Phase III AI chatbot requirements with MCP tools, OpenAI Agents SDK, and Cohere integration
- 🧪 Tests: none
- 📁 Files: Updated .specify/memory/constitution.md with comprehensive Phase III requirements
- 🔁 Next prompts: Ready to proceed with specification phase using /sp.specify to define the AI chatbot features
- 🧠 Reflection: Successfully transformed the constitution to encompass the AI chatbot functionality while maintaining backward compatibility with existing Phase II features

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin specification phase to detail the AI chatbot features