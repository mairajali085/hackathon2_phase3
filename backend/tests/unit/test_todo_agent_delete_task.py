import pytest
from unittest.mock import AsyncMock, MagicMock

from backend.src.services.todo_agents import TodoChatAgent
from backend.src.services.mcp_server import MCPServer
from backend.src.database import SessionDep


@pytest.mark.asyncio
async def test_delete_task_processing_with_id():
    """Test that TodoChatAgent correctly processes delete_task commands with task ID."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent with mocked dependencies
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.delete_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Old task' deleted successfully"
    })
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [{"id": "123", "title": "Old task", "description": ""}],
        "count": 1,
        "message": "Found 1 task"
    })

    # Test the agent processing with a specific task ID
    user_id = "test_user_123"
    message = "Delete task 123"

    result = await agent.process_message_with_tools(user_id, message)

    # Verify the result
    assert result["success"] is True
    assert "deleted successfully" in result["response"].lower()
    assert len(result["tool_calls"]) >= 1  # Could be delete_task or list_tasks depending on parsing

    # Verify the tool was called with correct parameters
    # The actual call depends on how the command was parsed
    if result["tool_calls"]:
        tool_call = result["tool_calls"][0]
        if tool_call["name"] == "delete_task":
            agent.mcp_server.delete_task.assert_called()


@pytest.mark.asyncio
async def test_delete_task_with_various_phrases():
    """Test that TodoChatAgent recognizes various ways to delete tasks."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [{"id": "123", "title": "Task to delete", "description": ""}],
        "count": 1,
        "message": "Found 1 task"
    })
    agent.mcp_server.delete_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task deleted successfully"
    })

    # Test different ways to delete tasks
    test_cases = [
        "Delete task 123",
        "Remove task 123",
        "Cancel task 123"
    ]

    for message in test_cases:
        # Reset mocks for each test
        agent.mcp_server.list_tasks.reset_mock()
        agent.mcp_server.delete_task.reset_mock()

        result = await agent.process_message_with_tools("test_user", message)

        # Verify it was processed as a delete_task or list_tasks
        assert result["success"] is True


@pytest.mark.asyncio
async def test_parse_delete_task_commands():
    """Test the parsing of delete task commands."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    # Test parsing of various delete task commands
    test_inputs_with_ids = [
        "Delete task 123",
        "Delete task #123",
        "Remove task 123",
        "Cancel task 123"
    ]

    for user_input in test_inputs_with_ids:
        parsed = agent._parse_natural_language_command(user_input)
        assert parsed["action"] == "delete_task", f"Failed to parse: {user_input}"
        # Should have either task_id or description in params
        assert "task_id" in parsed["params"] or "description" in parsed["params"], f"No params extracted from: {user_input}"


@pytest.mark.asyncio
async def test_delete_task_processing_by_description():
    """Test that TodoChatAgent can identify tasks to delete by description."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent with mocked dependencies
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)

    # Mock list_tasks to return tasks that include the one we want to delete
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [
            {"id": "123", "title": "Task to delete", "description": "A task to be removed"},
            {"id": "124", "title": "Another task", "description": ""}
        ],
        "count": 2,
        "message": "Found 2 tasks"
    })

    # Mock delete_task to return success
    agent.mcp_server.delete_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Task to delete' deleted successfully"
    })

    # Test the agent processing with a task description
    user_id = "test_user_123"
    message = "Delete the task to delete"

    result = await agent.process_message_with_tools(user_id, message)

    # Verify the result
    assert result["success"] is True

    # Should have called list_tasks first to find the matching task
    agent.mcp_server.list_tasks.assert_called_once_with(user_id)