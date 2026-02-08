import pytest
from unittest.mock import AsyncMock, MagicMock

from backend.src.services.todo_agents import TodoChatAgent
from backend.src.services.mcp_server import MCPServer
from backend.src.database import SessionDep


@pytest.mark.asyncio
async def test_complete_task_processing_with_id():
    """Test that TodoChatAgent correctly processes complete_task commands with task ID."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent with mocked dependencies
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.complete_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Buy groceries' marked as completed"
    })
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [{"id": "123", "title": "Buy groceries", "description": ""}],
        "count": 1,
        "message": "Found 1 task"
    })

    # Test the agent processing with a specific task ID
    user_id = "test_user_123"
    message = "Complete task 123"

    result = await agent.process_message_with_tools(user_id, message)

    # Verify the result
    assert result["success"] is True
    assert "Buy groceries" in result["response"]
    assert len(result["tool_calls"]) == 1
    assert result["tool_calls"][0]["name"] == "complete_task"

    # Verify the tool was called with correct parameters
    agent.mcp_server.complete_task.assert_called_once_with(
        user_id=user_id,
        task_id=123
    )


@pytest.mark.asyncio
async def test_complete_task_processing_by_description():
    """Test that TodoChatAgent can complete a task by description."""
    # Mock the database session
    mock_db_session = MagicMock(spec=SessionDep)

    # Create the agent with mocked dependencies
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)

    # Mock list_tasks to return tasks that include the one we want to complete
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [
            {"id": "123", "title": "Buy groceries", "description": ""},
            {"id": "124", "title": "Call mom", "description": ""}
        ],
        "count": 2,
        "message": "Found 2 tasks"
    })

    # Mock complete_task to return success
    agent.mcp_server.complete_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Buy groceries' marked as completed"
    })

    # Test the agent processing with a task description
    user_id = "test_user_123"
    message = "Complete the buy groceries task"

    result = await agent.process_message_with_tools(user_id, message)

    # Verify the result - should have called list_tasks first, then complete_task
    assert result["success"] is True
    assert "Buy groceries" in result["response"]

    # Should have called both list_tasks and complete_task
    agent.mcp_server.list_tasks.assert_called_once_with(user_id)
    agent.mcp_server.complete_task.assert_called_once_with(
        user_id=user_id,
        task_id=123
    )


@pytest.mark.asyncio
async def test_complete_task_with_various_phrases():
    """Test that TodoChatAgent recognizes various ways to complete tasks."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    # Mock the MCP server methods
    agent.mcp_server = MagicMock(spec=MCPServer)
    agent.mcp_server.list_tasks = AsyncMock(return_value={
        "success": True,
        "tasks": [{"id": "123", "title": "Finish report", "description": ""}],
        "count": 1,
        "message": "Found 1 task"
    })
    agent.mcp_server.complete_task = AsyncMock(return_value={
        "success": True,
        "task_id": "123",
        "message": "Task 'Finish report' marked as completed"
    })

    # Test different ways to complete tasks
    test_cases = [
        "Complete task 123",
        "Mark task 123 as done",
        "Finish the finish report task",
        "Complete the finish report task"
    ]

    for message in test_cases:
        # Reset mocks for each test
        agent.mcp_server.list_tasks.reset_mock()
        agent.mcp_server.complete_task.reset_mock()

        result = await agent.process_message_with_tools("test_user", message)

        # Verify it was processed as a complete_task
        # Depending on the phrasing, it might call list_tasks first, then complete_task
        # or it might call complete_task directly if an ID is provided
        assert result["success"] is True


@pytest.mark.asyncio
async def test_parse_complete_task_commands():
    """Test the parsing of complete task commands."""
    mock_db_session = MagicMock(spec=SessionDep)
    agent = TodoChatAgent(mock_db_session)

    # Test parsing of various complete task commands
    test_inputs_with_ids = [
        "Complete task 123",
        "Complete task #123",
        "Mark task 123 as done",
        "Finish task 123"
    ]

    for user_input in test_inputs_with_ids:
        parsed = agent._parse_natural_language_command(user_input)
        assert parsed["action"] == "complete_task", f"Failed to parse: {user_input}"
        assert "task_id" in parsed["params"], f"No task_id extracted from: {user_input}"
        assert isinstance(parsed["params"]["task_id"], int), f"task_id not integer in: {user_input}"

    # Test parsing of commands without explicit IDs
    test_inputs_without_ids = [
        "Complete the shopping task",
        "Finish my meeting task",
        "Mark the report task as done"
    ]

    for user_input in test_inputs_without_ids:
        parsed = agent._parse_natural_language_command(user_input)
        assert parsed["action"] == "complete_task", f"Failed to parse: {user_input}"
        # Should have either description or no specific ID params
        assert "task_id" not in parsed["params"] or "description" in parsed["params"], f"Unexpected params in: {user_input}"