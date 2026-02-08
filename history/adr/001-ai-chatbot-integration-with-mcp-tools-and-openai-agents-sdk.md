# ADR: AI Chatbot Integration with MCP Tools and OpenAI Agents SDK

## Status
Accepted

## Context
The project requires extending the existing Phase II Todo application with an AI-powered chatbot that can manage todos via natural language. The key challenge is to integrate this functionality while maintaining the existing architecture and ensuring backward compatibility.

## Decision
We will implement an AI chatbot using the OpenAI Agents SDK with Cohere as the LLM provider, integrated through MCP (Model Context Protocol) tools. The architecture will:

1. Use the OpenAI Agents SDK for agent orchestration and tool calling
2. Integrate Cohere as the LLM provider via adapter pattern
3. Implement MCP tools for database operations (add_task, list_tasks, etc.)
4. Maintain strict separation between AI logic and database operations
5. Ensure all state is persisted in the database for conversation continuity
6. Keep the backend stateless with no in-memory session storage

## Alternatives Considered
- Direct database access from AI agents: Rejected due to security and architectural concerns
- Separate AI service: Rejected due to complexity and integration challenges
- Custom LLM integration: Rejected in favor of standardized SDK approach
- In-memory conversation state: Rejected to maintain scalability and statelessness

## Rationale
This approach provides:
- Clean separation of concerns between AI logic and data persistence
- Scalability through stateless architecture
- Standardized tool integration via MCP protocol
- Flexibility to swap LLM providers through adapter pattern
- Backward compatibility with existing todo functionality

## Consequences
Positive:
- Scalable, stateless architecture
- Secure separation of AI and database layers
- Standardized tool integration
- Maintained backward compatibility

Negative:
- Additional complexity in tool coordination
- Potential latency in tool calls
- Dependency on external LLM provider (Cohere)

## Implementation Notes
- MCP tools must be pure functions accepting user_id for validation
- Conversation state stored in database with user isolation
- Error handling for LLM and tool call failures
- Authentication flows integrated with existing system