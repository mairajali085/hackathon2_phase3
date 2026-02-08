import pytest
from unittest.mock import AsyncMock, MagicMock
import os

from backend.src.services.todo_agents import TodoChatAgent
from backend.src.services.mcp_server import MCPServer
from backend.src.database import SessionDep


@pytest.mark.asyncio
async def test_add_task_processing(monkeypatch):
    """Test that TodoChatAgent correctly processes add_task commands."""
    # Mock the COHERE_API_KEY environment variable
    monkeypatch.setenv("COHERE_API_KEY", "fake-cohere-key")

    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent with mocked dependencies
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.add_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Buy groceries' created successfully"
    })
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [],
        "count": 0,
        "message": "No tasks found"
    })

    # Mock the Cohere adapter
    agent.cohere_adapter = MagicMock()
    agent.cohere_adapter.chat_completion = AsyncMock(return_value={
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "Task 'Buy groceries' created successfully"
                },
                "finish_reason": "stop"
            }
        ],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "total_tokens": 15
        },
        "model": "command-r-plus"
    })

    # Test the agent processing
    user_id = "test_user_123"
    message = "Add a task: Buy groceries"

    result = await agent.process_message_with_tools(user_id, message)

    # Verify the result
    assert result["success"] is True
    assert "Buy groceries" in result["response"]
    assert len(result["tool_calls"]) == 1
    assert result["tool_calls"][0]["name"] == "add_task"

    # Verify the tool was called with correct parameters
    agent.mcp_server.add_task.assert_called_once_with(
        user_id=user_id,
        title="Buy groceries"
    )


@pytest.mark.asyncio
async def test_add_task_with_various_phrases():
    """Test that TodoChatAgent recognizes various ways to add tasks."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [],
        "count": 0,
        "message": "No tasks found"
    })

    # Test different ways to add tasks
    test_cases = [
        "Add a task: Buy milk",
        "Create task: Call mom",
        "Add task: Finish report",
        "Make a task: Exercise for 30 minutes"
    ]

    for message in test_cases:
        agent.mcp_server.add_task = AsyncMock(return_value={
            "success": True,
            "task_id": "123",
            "message": f"Task created successfully"
        })

        result = await agent.process_message_with_tools("test_user", message)

        # Verify it was processed as an add_task
        assert result["success"] is True
        assert any(call["name"] == "add_task" for call in result["tool_calls"]), f"Failed for message: {message}"


@pytest.mark.asyncio
async def test_parse_add_task_commands():
    """Test the parsing of add task commands."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    # Test parsing of various add task commands
    test_inputs = [
        "Add a task: Buy groceries",
        "Create task to call the doctor",
        "Add task: Complete the project by Friday",
        "Make a task: Schedule meeting with team"
    ]

    for user_input in test_inputs:
        parsed = agent._parse_natural_language_command(user_input)
        assert parsed["action"] == "add_task", f"Failed to parse: {user_input}"
        assert "title" in parsed["params"], f"No title extracted from: {user_input}"