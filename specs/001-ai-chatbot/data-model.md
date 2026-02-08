# Data Model: Todo AI Chatbot

## Entities

### Conversation
Represents a user's chat session with metadata including user_id, creation timestamp, and last activity

**Fields**:
- id: UUID (primary key)
- user_id: UUID (foreign key to users table, required)
- created_at: DateTime (timestamp, required, default: now)
- updated_at: DateTime (timestamp, required, default: now)
- title: String (optional, max length: 100, default: "New Conversation")

**Relationships**:
- Belongs to User (many-to-one)
- Has many Messages (one-to-many)

**Validation rules**:
- user_id must reference existing user
- created_at and updated_at automatically managed
- title optional, max 100 characters if provided

**State transitions**:
- Created when first message is sent without existing conversation_id
- Updated when new messages are added

### Message
Represents individual messages in a conversation with content, sender type (user/assistant), timestamp, and associated conversation_id

**Fields**:
- id: UUID (primary key)
- conversation_id: UUID (foreign key to conversations table, required)
- role: String (required, values: "user" | "assistant" | "tool")
- content: Text (required, max length: 4000)
- timestamp: DateTime (required, default: now)
- tool_calls: JSON (optional, stores tool call information)
- tool_call_result: JSON (optional, stores tool call results)

**Relationships**:
- Belongs to Conversation (many-to-one)
- user_id inherited from conversation for validation

**Validation rules**:
- conversation_id must reference existing conversation
- role must be one of allowed values
- content required and limited to 4000 characters
- timestamp automatically managed
- tool_calls and tool_call_result only valid for appropriate roles

**State transitions**:
- Created when new message is added to conversation
- Immutable after creation (append-only model)

### TodoChatAgent (Conceptual)
Represents the AI agent that processes natural language requests and orchestrates MCP tool calls to manage user tasks

**Attributes**:
- agent_id: String (unique identifier)
- instructions: Text (system prompt and instructions)
- tools: Array (registered MCP tools)
- model_config: Object (Cohere-specific configuration)

**Relationships**:
- Interacts with Conversations and Messages (through API)
- Uses MCP tools for database operations

**Validation rules**:
- Must not access database directly
- Must use only registered MCP tools
- Must validate user_id on each operation

## Constraints

### User Data Isolation
- All queries must include user_id filter
- Cross-user data access forbidden
- Conversation access limited to owning user

### Data Integrity
- Foreign key relationships enforced
- Timestamps automatically managed
- Required fields validated

### Security
- All user inputs sanitized
- Role-based access control enforced
- Authentication verified on each request

## Indexes

### Conversations Table
- Index on user_id (for efficient user-specific queries)
- Composite index on (user_id, created_at) (for chronological retrieval)

### Messages Table
- Index on conversation_id (for conversation-specific queries)
- Index on role (for role-based filtering)
- Composite index on (conversation_id, timestamp) (for chronological message retrieval)