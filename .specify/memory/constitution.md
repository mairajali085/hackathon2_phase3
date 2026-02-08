<!-- SYNC IMPACT REPORT:
     2→Version change: 1.0.0 → 2.0.0
     3→List of modified principles: All principles (Phase III expansion)
     4→Added sections: Phase III AI Chatbot, MCP Tools, OpenAI Agents SDK, Cohere integration
     5→Removed sections: N/A
     6→Templates requiring updates:
     7→- ✅ .specify/templates/plan-template.md - updated with constitution checks
     8→- ✅ .specify/templates/spec-template.md - updated with functional requirements
     9→- ✅ .specify/templates/tasks-template.md - updated with tech stack tasks
    10→- ⚠ .specify/templates/commands/*.md - pending review
    11→- ⚠ README.md - pending review
    12→Follow-up TODOs: Update documentation for AI chatbot features
    13→-->

# Hackathon Phase III: AI-Powered Todo Chatbot Constitution

## 1. PROJECT CONTEXT

This project is Phase III of an existing Todo Full-Stack Web Application.

- Phase II backend already exists and MUST NOT be re-architected.
- The AI chatbot must integrate directly into the existing FastAPI backend.
- No parallel backend, no duplicate APIs, no new authentication system.

The chatbot extends the system — it does NOT replace it.

## 2. CORE OBJECTIVE

Build a stateless AI-powered Todo chatbot that:

- Manages todos via natural language
- Fully controls all existing todo functionality
- Works per authenticated user
- Persists all state in the database
- Resumes conversations after server restarts

## 3. NON-NEGOTIABLE ARCHITECTURAL RULES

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

## 4. AI FRAMEWORK & MODEL RULES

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

## 5. MCP SERVER RULES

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

## 6. AGENT BEHAVIOR RULES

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

## 7. AUTHENTICATION & USER CONTEXT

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

## 8. CHAT ENDPOINT RULES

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

## 9. ERROR HANDLING RULES

1. Errors MUST be handled gracefully.
2. The agent MUST:
   - Apologize briefly
   - Explain the issue in human language
   - Suggest corrective action

3. System errors MUST NOT:
   - Leak stack traces
   - Expose internal implementation
   - Blame the user

## 10. DEVELOPMENT PROCESS RULES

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

## 11. DELIVERY REQUIREMENTS

The final system MUST:

- Integrate into the existing full-stack app
- Use Cohere via OpenAI Agents SDK
- Manage todos fully via natural language
- Persist all conversation state
- Remain stateless and scalable
- Be production-ready

Failure to meet any rule above is a failure of the system.

## 12. BACKWARD COMPATIBILITY

Maintain full backward compatibility with existing Phase II functionality:
- All existing API endpoints must continue to work
- Existing database schema remains unchanged
- Authentication system remains intact
- Frontend continues to function as before

## Version Control
**Version**: 2.0.0 | **Ratified**: 2026-01-28 | **Last Amended**: 2026-01-28