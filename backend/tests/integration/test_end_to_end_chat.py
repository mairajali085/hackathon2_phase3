import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from backend.src.services.todo_agents import TodoChatAgent
from backend.src.services.chat_service import ChatService
from backend.src.services.mcp_server import MCPServer
from backend.database import SessionDep


@pytest.mark.asyncio
async def test_end_to_end_chat_flow():
    """End-to-end test of the chat functionality."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the chat service with mocked dependencies
    chat_service = ChatService(mock_db_session)

    # Mock the agent and its dependencies
    chat_service.agent = MagicMock(spec=TodoChatAgent)

    # Mock the MCP server methods
    chat_service.agent.mcp_server = MagicMock(spec=MCPServer)
    chat_service.agent.mcp_server.add_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Buy groceries' created successfully"
    })
    chat_service.agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [{"id": "123", "title": "Buy groceries", "description": "", "completed": False}],
        "count": 1,
        "message": "Found 1 task"
    })
    chat_service.agent.mcp_server.complete_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Buy groceries' marked as completed"
    })

    # Mock the agent's processing method
    chat_service.agent.process_message_with_tools = AsyncMock(return_value={
        "response": "Task 'Buy groceries' created successfully",
        "tool_calls": [{"name": "add_task", "arguments": {"title": "Buy groceries"}}],
        "tool_results": [{"result": {"success": True, "task_id": "123", "message": "Task 'Buy groceries' created successfully"}}],
        "success": True
    })

    # Test the full chat flow
    user_id = "test_user_123"
    message = "Add a task: Buy groceries"
    conversation_id = None

    result = await chat_service.process_chat_message(user_id, message, conversation_id)

    # Verify the result
    assert result["success"] is True
    assert "Buy groceries" in result["response"]
    assert result["conversation_id"] is not None
    assert len(result["tool_calls"]) > 0

    # Verify that the agent was called with the correct parameters
    chat_service.agent.process_message_with_tools.assert_called_once()


@pytest.mark.asyncio
async def test_conversation_continuity():
    """Test that conversation history is maintained across messages."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the chat service with mocked dependencies
    chat_service = ChatService(mock_db_session)

    # Mock conversation loading
    chat_service._get_or_create_conversation = AsyncMock(return_value=MagicMock(id="conv_123"))

    # Mock the agent and its dependencies
    chat_service.agent = MagicMock(spec=TodoChatAgent)
    chat_service.agent.process_message_with_tools = AsyncMock(return_value={
        "response": "Task added successfully",
        "tool_calls": [],
        "tool_results": [],
        "success": True
    })

    # Mock conversation context loading
    chat_service._load_conversation_context = AsyncMock(return_value=[
        {"role": "user", "content": "Previous message", "timestamp": "2023-01-01T00:00:00Z", "tool_calls": [], "tool_call_result": []}
    ])

    # Test conversation with history
    user_id = "test_user_123"
    message = "Add another task: Call mom"
    conversation_id = "conv_123"

    result = await chat_service.process_chat_message(user_id, message, conversation_id)

    # Verify the result
    assert result["success"] is True

    # Verify that the context was loaded
    chat_service._load_conversation_context.assert_called_once_with("conv_123", user_id)


def test_input_sanitization():
    """Test that user inputs are properly sanitized."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent
    agent = TodoChatAgent(mock_db_session)

    # Test sanitization of potentially harmful inputs
    test_inputs = [
        "<script>alert('xss')</script>Buy groceries",
        "javascript:alert('xss');Add task: Buy groceries",
        "Add task: Buy groceries<script>",
        "   Add task: Buy groceries   ",  # Test stripping
    ]

    for test_input in test_inputs:
        sanitized = agent._sanitize_input(test_input)

        # Verify that dangerous patterns are removed
        assert '<script' not in sanitized.lower()
        assert 'javascript:' not in sanitized.lower()
        assert sanitized == sanitized.strip()  # Should be stripped