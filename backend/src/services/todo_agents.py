"""
TodoChatAgent for Todo AI Chatbot

This module implements the TodoChatAgent that processes natural language
requests and orchestrates MCP tool calls to manage user tasks.
"""

from typing import Dict, List, Any, Optional
import sys
from pathlib import Path

# Add the backend directory to the path to ensure imports work
backend_dir = Path(__file__).parent.parent.parent.absolute()
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

try:
    from .mcp_server import MCPServer
    from src.database import SessionDep
    from .cohere_adapter import CohereAdapter
except ImportError:
    try:
        from .mcp_server import MCPServer
        from .database import SessionDep
        from .cohere_adapter import CohereAdapter
    except ImportError:
        from ..mcp_server import MCPServer
        from ..database import SessionDep
        from ..cohere_adapter import CohereAdapter

import json
from datetime import datetime


class TodoChatAgent:
    """
    The primary AI agent that processes natural language todo commands,
    selects appropriate MCP tools, chains tools when required, and generates
    friendly confirmations.
    """

    def __init__(self, db_session: SessionDep):
        """
        Initialize the TodoChatAgent with database session and MCP tools.

        Args:
            db_session: Database session dependency
        """
        self.db_session = db_session
        self.mcp_server = MCPServer(db_session)
        self.cohere_adapter = CohereAdapter()

        # Define the system prompt for the agent with detailed instructions
        self.system_prompt = """
        You are a helpful todo management assistant. You can help users manage their tasks using natural language.
        You have access to the following tools:
        - add_task: Add a new task with title and optional description
        - list_tasks: List tasks with optional status filter (all, pending, completed)
        - complete_task: Mark a task as completed by ID
        - delete_task: Delete a task by ID
        - update_task: Update a task by ID with new title, description, or completion status

        When a user gives you a command, think step by step:
        1. Identify what the user wants to do
        2. Determine which tool(s) to use
        3. Extract the necessary parameters
        4. Call the appropriate tool(s)
        5. Generate a friendly response based on the result

        Always ensure user data isolation - users can only access their own tasks.
        If a user tries to access another user's tasks or performs an unsupported action, politely decline.

        Tool usage examples:
        - For "Add a task: Buy groceries" -> use add_task with title="Buy groceries"
        - For "Show my tasks" -> use list_tasks
        - For "Complete task 1" -> use complete_task with task_id=1
        - For "Delete the meeting task" -> use list_tasks first to identify the task, then delete_task
        - For "Update task 1 to 'Call doctor'" -> use update_task with task_id=1 and title="Call doctor"
        """

        # Define available tools for the agent
        self.tools = {
            "add_task": self.mcp_server.add_task,
            "list_tasks": self.mcp_server.list_tasks,
            "complete_task": self.mcp_server.complete_task,
            "delete_task": self.mcp_server.delete_task,
            "update_task": self.mcp_server.update_task
        }

    async def process_message(self, user_id: str, message: str) -> Dict[str, Any]:
        """
        Process a natural language message and return AI response with tool call results.

        Args:
            user_id: The ID of the authenticated user
            message: The user's message to process

        Returns:
            Dictionary with AI response and tool call results
        """
        try:
            # Prepare the conversation history for the LLM
            # In a real implementation, we'd load actual conversation history
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": message}
            ]

            # Get response from the LLM
            llm_response = await self.cohere_adapter.chat_completion(
                messages=messages,
                model="command-r-plus",
                temperature=0.7
            )

            # For now, return the response directly
            # In a more sophisticated implementation, we would:
            # 1. Parse the response to determine if tool calls are needed
            # 2. Execute the appropriate MCP tools
            # 3. Format the response appropriately

            # Placeholder logic for demonstration - in reality, this would involve
            # proper parsing of the LLM response to identify tool calls
            response_content = llm_response.get("choices", [{}])[0].get("message", {}).get("content", "")

            # Return the response
            return {
                "response": response_content,
                "tool_calls": [],
                "tool_results": [],
                "success": True
            }

        except Exception as e:
            return {
                "response": f"I'm sorry, I encountered an error: {str(e)}",
                "tool_calls": [],
                "tool_results": [],
                "success": False,
                "error": str(e)
            }

    def _sanitize_input(self, user_input: str) -> str:
        """
        Sanitize user input to prevent injection attacks and ensure safe processing.

        Args:
            user_input: Raw user input

        Returns:
            Sanitized user input
        """
        # Remove potentially dangerous characters/sequences
        sanitized = user_input.replace('<script', '').replace('javascript:', '') \
                    .replace('vbscript:', '').replace('onerror', '').replace('onload', '')

        # Strip leading/trailing whitespace
        sanitized = sanitized.strip()

        # Limit length to prevent overly long inputs
        if len(sanitized) > 1000:
            sanitized = sanitized[:1000]

        return sanitized

    def _parse_natural_language_command(self, user_input: str) -> Dict[str, Any]:
        """
        Parse natural language input to determine the appropriate action and parameters.
        This is a more sophisticated parser that extracts task IDs and parameters from natural language.

        Args:
            user_input: Natural language command from user

        Returns:
            Dictionary with action and parameters
        """
        import re

        # Sanitize the input first
        sanitized_input = self._sanitize_input(user_input)
        user_input_lower = sanitized_input.lower()
        original_input = sanitized_input

        # Pattern matching for add_task
        if any(word in user_input_lower for word in ["add", "create", "new task", "make task", "add task"]):
            # Extract title using various patterns
            title = original_input
            # Look for patterns like "add task: title" or "add 'title'" or "add title"
            patterns = [
                r"(?:add|create|make)\s+(?:a\s+)?(?:task\s*:?\s*|\s*)(?:\"([^\"]+)\"|\'([^\']+)\'|([^\.!\?]+))",
                r"(?:add|create|make)\s+(.+)"
            ]

            for pattern in patterns:
                match = re.search(pattern, original_input, re.IGNORECASE)
                if match:
                    # Get the first non-None group from the match
                    groups = match.groups()
                    for group in groups:
                        if group and group.strip():
                            title = group.strip()
                            break
                    break

            # Clean up the title
            title = re.sub(r'^task\s*:?\s*', '', title, flags=re.IGNORECASE).strip()

            return {
                "action": "add_task",
                "params": {
                    "title": title[:200]  # Limit title length
                }
            }

        # Pattern matching for complete_task
        elif any(word in user_input_lower for word in ["complete", "done", "finish", "mark done", "mark complete"]):
            # Look for task identifiers like numbers, titles, etc.
            # Pattern: "complete task 1" or "mark task 'buy groceries' as complete"
            task_id_match = re.search(r'(?:task|number|#)\s*(\d+)', original_input, re.IGNORECASE)
            if task_id_match:
                return {
                    "action": "complete_task",
                    "params": {
                        "task_id": int(task_id_match.group(1))
                    }
                }

            # If no numeric ID found, return the description for further processing
            desc_match = re.search(r'(?:complete|done|finish|mark done|mark complete)\s+(?:task\s+)?(.+)', original_input, re.IGNORECASE)
            if desc_match:
                return {
                    "action": "complete_task",
                    "params": {
                        "description": desc_match.group(1).strip()
                    }
                }

            return {
                "action": "complete_task",
                "params": {}
            }

        # Pattern matching for list_tasks
        elif any(word in user_input_lower for word in ["list", "show", "view", "my tasks", "all tasks"]):
            # Check for status filters
            if "pending" in user_input_lower or "incomplete" in user_input_lower:
                return {
                    "action": "list_tasks",
                    "params": {"status": "pending"}
                }
            elif "completed" in user_input_lower or "done" in user_input_lower:
                return {
                    "action": "list_tasks",
                    "params": {"status": "completed"}
                }
            else:
                return {
                    "action": "list_tasks",
                    "params": {}
                }

        # Pattern matching for delete_task
        elif any(word in user_input_lower for word in ["delete", "remove", "cancel", "remove task"]):
            # Look for task identifiers
            task_id_match = re.search(r'(?:task|number|#)\s*(\d+)', original_input, re.IGNORECASE)
            if task_id_match:
                return {
                    "action": "delete_task",
                    "params": {
                        "task_id": int(task_id_match.group(1))
                    }
                }

            # If no numeric ID found, return the description for further processing
            desc_match = re.search(r'(?:delete|remove|cancel)\s+(?:task\s+)?(.+)', original_input, re.IGNORECASE)
            if desc_match:
                return {
                    "action": "delete_task",
                    "params": {
                        "description": desc_match.group(1).strip()
                    }
                }

            return {
                "action": "delete_task",
                "params": {}
            }

        # Pattern matching for update_task
        elif any(word in user_input_lower for word in ["update", "change", "modify", "edit", "update task"]):
            # Look for task identifiers and new content
            task_id_match = re.search(r'(?:task|number|#)\s*(\d+)', original_input, re.IGNORECASE)
            if task_id_match:
                # Try to extract what to update
                update_match = re.search(r'(?:update|change|modify|edit)\s+task\s*\d+\s+(?:to|with|as)?\s*(.+)', original_input, re.IGNORECASE)
                if update_match:
                    new_title = update_match.group(1).strip()
                    return {
                        "action": "update_task",
                        "params": {
                            "task_id": int(task_id_match.group(1)),
                            "title": new_title[:200]
                        }
                    }

                return {
                    "action": "update_task",
                    "params": {
                        "task_id": int(task_id_match.group(1))
                    }
                }

            # If no numeric ID found, return description for further processing
            desc_match = re.search(r'(?:update|change|modify|edit)\s+(?:task\s+)?(.+)', original_input, re.IGNORECASE)
            if desc_match:
                return {
                    "action": "update_task",
                    "params": {
                        "description": desc_match.group(1).strip()
                    }
                }

            return {
                "action": "update_task",
                "params": {}
            }

        else:
            return {
                "action": "unknown",
                "params": {}
            }

    async def _execute_tool_chain(self, user_id: str, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute a chain of tools in sequence, passing results from one to the next.

        Args:
            user_id: The ID of the authenticated user
            actions: List of actions to execute in sequence

        Returns:
            Dictionary with the final result of the tool chain
        """
        results = []

        for action in actions:
            action_name = action.get("action")
            params = action.get("params", {})

            if action_name in self.tools:
                # Add user_id to the parameters for the tool call
                tool_params = {"user_id": user_id, **params}

                # Execute the tool
                result = await self.tools[action_name](**tool_params)
                results.append({
                    "action": action_name,
                    "params": params,
                    "result": result
                })
            else:
                results.append({
                    "action": action_name,
                    "params": params,
                    "result": {"success": False, "error": f"Unknown action: {action_name}"}
                })

        return {
            "success": all(result["result"].get("success", False) for result in results),
            "results": results
        }

    async def process_message_with_tools(self, user_id: str, message: str, conversation_history: list = None) -> Dict[str, Any]:
        """
        Enhanced version that processes messages and executes appropriate tools.
        This method integrates more closely with the LLM's tool calling capabilities and uses conversation history for context.

        Args:
            user_id: The ID of the authenticated user
            message: The user's message to process
            conversation_history: Optional list of previous messages for context

        Returns:
            Dictionary with AI response and tool call results
        """
        try:
            # Parse the natural language command
            parsed_command = self._parse_natural_language_command(message)
            action = parsed_command["action"]
            params = parsed_command["params"]

            response = ""
            tool_calls = []
            tool_results = []

            # Execute the appropriate MCP tool based on the parsed command
            if action == "add_task":
                result = await self.mcp_server.add_task(user_id, **params)
                response = result.get("message", "Task added successfully")
                tool_calls.append({"name": "add_task", "arguments": params})
                tool_results.append({"result": result})
            elif action == "list_tasks":
                result = await self.mcp_server.list_tasks(user_id, **params)
                task_count = result.get("count", 0)
                response = f"You have {task_count} tasks. {result.get('message', '')}"
                tool_calls.append({"name": "list_tasks", "arguments": params})
                tool_results.append({"result": result})
            elif action == "complete_task":
                # Handle different ways to identify the task to complete
                if "task_id" in params:
                    # We have a specific task ID
                    result = await self.mcp_server.complete_task(user_id, params["task_id"])
                    response = result.get("message", "Task completed successfully")
                    tool_calls.append({"name": "complete_task", "arguments": params})
                    tool_results.append({"result": result})
                elif "description" in params:
                    # Need to find the task by description
                    list_result = await self.mcp_server.list_tasks(user_id)
                    if list_result.get("success"):
                        tasks = list_result.get("tasks", [])
                        # Find the task that matches the description
                        matched_task = None
                        for task in tasks:
                            if params["description"].lower() in task["title"].lower() or \
                               params["description"].lower() in (task["description"] or "").lower():
                                matched_task = task
                                break

                        if matched_task:
                            result = await self.mcp_server.complete_task(user_id, int(matched_task["id"]))
                            response = result.get("message", f"Task '{matched_task['title']}' completed successfully")
                            tool_calls.append({"name": "complete_task", "arguments": {"task_id": int(matched_task["id"])}})
                            tool_results.append({"result": result})
                        else:
                            response = f"I couldn't find a task matching '{params['description']}'. Here are your tasks:"
                            tool_calls.append({"name": "list_tasks", "arguments": {}})
                            tool_results.append({"result": list_result})
                            response += f" {list_result.get('message', '')}"
                    else:
                        response = "I couldn't retrieve your tasks to complete the requested task."
                        tool_calls.append({"name": "list_tasks", "arguments": {}})
                        tool_results.append({"result": list_result})
                else:
                    # Just list tasks to help user identify which to complete
                    result = await self.mcp_server.list_tasks(user_id)
                    response = f"I found {result.get('count', 0)} tasks for you. Please specify which one to complete by name or ID."
                    tool_calls.append({"name": "list_tasks", "arguments": {}})
                    tool_results.append({"result": result})
            elif action == "delete_task":
                # Handle different ways to identify the task to delete
                if "task_id" in params:
                    # We have a specific task ID
                    result = await self.mcp_server.delete_task(user_id, params["task_id"])
                    response = result.get("message", "Task deleted successfully")
                    tool_calls.append({"name": "delete_task", "arguments": params})
                    tool_results.append({"result": result})
                elif "description" in params:
                    # Need to find the task by description
                    list_result = await self.mcp_server.list_tasks(user_id)
                    if list_result.get("success"):
                        tasks = list_result.get("tasks", [])
                        # Find the task that matches the description
                        matched_task = None
                        for task in tasks:
                            if params["description"].lower() in task["title"].lower() or \
                               params["description"].lower() in (task["description"] or "").lower():
                                matched_task = task
                                break

                        if matched_task:
                            result = await self.mcp_server.delete_task(user_id, int(matched_task["id"]))
                            response = result.get("message", f"Task '{matched_task['title']}' deleted successfully")
                            tool_calls.append({"name": "delete_task", "arguments": {"task_id": int(matched_task["id"])}})
                            tool_results.append({"result": result})
                        else:
                            response = f"I couldn't find a task matching '{params['description']}'. Here are your tasks:"
                            tool_calls.append({"name": "list_tasks", "arguments": {}})
                            tool_results.append({"result": list_result})
                            response += f" {list_result.get('message', '')}"
                    else:
                        response = "I couldn't retrieve your tasks to delete the requested task."
                        tool_calls.append({"name": "list_tasks", "arguments": {}})
                        tool_results.append({"result": list_result})
                else:
                    # Just list tasks to help user identify which to delete
                    result = await self.mcp_server.list_tasks(user_id)
                    response = f"I found {result.get('count', 0)} tasks for you. Please specify which one to delete by name or ID."
                    tool_calls.append({"name": "list_tasks", "arguments": {}})
                    tool_results.append({"result": result})
            elif action == "update_task":
                # Handle different ways to identify the task to update
                if "task_id" in params and ("title" in params or "description" in params or "completed" in params):
                    # We have a specific task ID and update parameters
                    result = await self.mcp_server.update_task(user_id, params["task_id"], **{k: v for k, v in params.items() if k != "task_id"})
                    response = result.get("message", "Task updated successfully")
                    tool_calls.append({"name": "update_task", "arguments": params})
                    tool_results.append({"result": result})
                elif "description" in params:
                    # Need to find the task by description first
                    list_result = await self.mcp_server.list_tasks(user_id)
                    if list_result.get("success"):
                        tasks = list_result.get("tasks", [])
                        # Find the task that matches the description
                        matched_task = None
                        for task in tasks:
                            if params["description"].lower() in task["title"].lower() or \
                               params["description"].lower() in (task["description"] or "").lower():
                                matched_task = task
                                break

                        if matched_task:
                            # If we're updating based on description, we need more context
                            response = f"I found a task matching '{params['description']}': '{matched_task['title']}'. What would you like to update about this task?"
                            tool_calls.append({"name": "list_tasks", "arguments": {}})
                            tool_results.append({"result": {"success": True, "tasks": [matched_task], "count": 1, "message": f"Found matching task: {matched_task['title']}"}})
                        else:
                            response = f"I couldn't find a task matching '{params['description']}'. Here are your tasks:"
                            tool_calls.append({"name": "list_tasks", "arguments": {}})
                            tool_results.append({"result": list_result})
                            response += f" {list_result.get('message', '')}"
                    else:
                        response = "I couldn't retrieve your tasks to update the requested task."
                        tool_calls.append({"name": "list_tasks", "arguments": {}})
                        tool_results.append({"result": list_result})
                else:
                    # Just list tasks to help user identify which to update
                    result = await self.mcp_server.list_tasks(user_id)
                    response = f"I found {result.get('count', 0)} tasks for you. Please specify which one to update by name or ID."
                    tool_calls.append({"name": "list_tasks", "arguments": {}})
                    tool_results.append({"result": result})
            else:
                # If we don't recognize the command, use the LLM to generate a helpful response
                # Include conversation history for context
                messages = []

                # Add system prompt
                messages.append({"role": "system", "content": self.system_prompt})

                # Add conversation history if available
                if conversation_history:
                    for hist_msg in conversation_history:
                        # Map role from our system to OpenAI-style roles
                        role_map = {
                            "user": "user",
                            "assistant": "assistant",
                            "tool": "assistant"  # Tools are executed by the assistant
                        }

                        mapped_role = role_map.get(hist_msg.get("role", "user"), "user")

                        # Add the message content
                        messages.append({
                            "role": mapped_role,
                            "content": hist_msg.get("content", "")
                        })

                # Add the current user message
                messages.append({"role": "user", "content": message})

                llm_response = await self.cohere_adapter.chat_completion(
                    messages=messages,
                    model="command-r-plus",
                    temperature=0.7
                )

                # Extract the response content from the Cohere adapter's OpenAI-compatible format
                choices = llm_response.get("choices", [])
                if choices:
                    response = choices[0].get("message", {}).get("content", "I'm not sure how to help with that.")
                else:
                    response = "I'm not sure how to help with that."

            return {
                "response": response,
                "tool_calls": tool_calls,
                "tool_results": tool_results,
                "success": True
            }
        except Exception as e:
            return {
                "response": f"I'm sorry, I encountered an error: {str(e)}",
                "tool_calls": [],
                "tool_results": [],
                "success": False,
                "error": str(e)
            }