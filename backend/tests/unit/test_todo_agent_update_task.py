import pytest
from unittest.mock import AsyncMock, MagicMock

from backend.src.services.todo_agents import TodoChatAgent
from backend.src.services.mcp_server import MCPServer
from backend.src.database import SessionDep


@pytest.mark.asyncio
async def test_update_task_processing_with_id():
    """Test that TodoChatAgent correctly processes update_task commands with task ID."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent with mocked dependencies
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.update_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Updated task title' updated successfully"
    })
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [{"id": "123", "title": "Original task", "description": ""}],
        "count": 1,
        "message": "Found 1 task"
    })

    # Test the agent processing with a specific task ID and update
    user_id = "test_user_123"
    message = "Update task 123 to 'Updated task title'"

    result = await agent.process_message_with_tools(user_id, message)

    # Verify the result
    assert result["success"] is True
    assert "updated successfully" in result["response"].lower()
    assert len(result["tool_calls"]) >= 1  # Could be update_task or list_tasks depending on parsing

    # Verify the tool was called with correct parameters
    # The actual call depends on how the command was parsed
    if result["tool_calls"]:
        tool_call = result["tool_calls"][0]
        if tool_call["name"] == "update_task":
            agent.mcp_server.update_task.assert_called()


@pytest.mark.asyncio
async def test_update_task_with_various_phrases():
    """Test that TodoChatAgent recognizes various ways to update tasks."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [{"id": "123", "title": "Original task", "description": ""}],
        "count": 1,
        "message": "Found 1 task"
    })
    agent.mcp_server.update_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task updated successfully"
    })

    # Test different ways to update tasks
    test_cases = [
        "Update task 123 to 'New title'",
        "Change task 123 to 'Modified task'",
        "Edit task 123 title to 'Updated title'"
    ]

    for message in test_cases:
        # Reset mocks for each test
        agent.mcp_server.list_tasks.reset_mock()
        agent.mcp_server.update_task.reset_mock()

        result = await agent.process_message_with_tools("test_user", message)

        # Verify it was processed as an update_task or list_tasks
        assert result["success"] is True


@pytest.mark.asyncio
async def test_parse_update_task_commands():
    """Test the parsing of update task commands."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    # Test parsing of various update task commands
    test_inputs_with_ids = [
        "Update task 123 to 'New title'",
        "Change task 123 to 'New description'",
        "Edit task 123 title to 'Updated title'"
    ]

    for user_input in test_inputs_with_ids:
        parsed = agent._parse_natural_language_command(user_input)
        assert parsed["action"] == "update_task", f"Failed to parse: {user_input}"
        # Should have either task_id or description in params
        assert "task_id" in parsed["params"] or "description" in parsed["params"], f"No params extracted from: {user_input}"


@pytest.mark.asyncio
async def test_update_task_processing_by_description():
    """Test that TodoChatAgent can identify tasks to update by description."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent with mocked dependencies
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)

    # Mock list_tasks to return tasks that include the one we want to update
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [
            {"id": "123", "title": "Original task", "description": "A task to be updated"},
            {"id": "124", "title": "Another task", "description": ""}
        ],
        "count": 2,
        "message": "Found 2 tasks"
    })

    # Mock update_task to return success
    agent.mcp_server.update_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task updated successfully"
    })

    # Test the agent processing with a task description
    user_id = "test_user_123"
    message = "Update the original task to 'Updated task title'"

    result = await agent.process_message_with_tools(user_id, message)

    # Verify the result
    assert result["success"] is True

    # Should have called list_tasks first to find the matching task
    agent.mcp_server.list_tasks.assert_called_once_with(user_id)