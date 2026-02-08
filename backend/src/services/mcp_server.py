"""
MCP Server Implementation for Todo AI Chatbot

This module implements the Model Context Protocol (MCP) server for managing
todo operations. All database operations go through these MCP tools to ensure
proper user isolation and security.
"""

from typing import Dict, List, Optional
from datetime import datetime
import sys
from pathlib import Path

# Add the backend directory to the path to ensure imports work
backend_dir = Path(__file__).parent.parent.parent.absolute()
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

# Note: These imports will be used when we implement conversation features
# from ..models.message import Message, MessageCreate
# from ..models.conversation import Conversation, ConversationCreate
try:
    from src.database import SessionDep
    from models.task import Task, TaskUpdate, TaskCreate, User
except ImportError:
    try:
        from .database import SessionDep
        from .models.task import Task, TaskUpdate, TaskCreate, User
    except ImportError:
        from ..database import SessionDep
        from ..models.task import Task, TaskUpdate, TaskCreate, User


class MCPServer:
    """
    MCP Server that exposes tools for todo operations.
    All operations are stateless and require user_id validation.
    """

    def __init__(self, db_session: SessionDep):
        self.db = db_session

    async def add_task(self, user_id: str, title: str, description: Optional[str] = None) -> Dict:
        """
        MCP tool to add a new task for a user.

        Args:
            user_id: The ID of the user who owns the task
            title: The title of the task
            description: Optional description of the task

        Returns:
            Dictionary with task creation result
        """
        try:
            # Validate user exists
            user = self.db.get(User, user_id)
            if not user:
                return {
                    "success": False,
                    "error": "User not found",
                    "message": "Could not create task: invalid user"
                }

            # Create the task
            task_data = TaskCreate(
                title=title,
                description=description,
                user_id=user_id,
                completed=False,
                priority="medium",
                status="pending"
            )

            # Create Task instance from the data
            task = Task(**task_data.model_dump())
            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{task.title}' created successfully"
            }
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create task"
            }

    async def list_tasks(self, user_id: str, status: Optional[str] = None) -> Dict:
        """
        MCP tool to list tasks for a user.

        Args:
            user_id: The ID of the user whose tasks to list
            status: Optional filter for task status (pending, completed, all)

        Returns:
            Dictionary with list of user's tasks
        """
        try:
            # Validate user exists
            user = self.db.get(User, user_id)
            if not user:
                return {
                    "success": False,
                    "error": "User not found",
                    "message": "Could not list tasks: invalid user"
                }

            # Query tasks for the user
            query = self.db.query(Task).filter(Task.user_id == user_id)

            if status and status.lower() != "all":
                if status.lower() == "completed":
                    query = query.filter(Task.completed == True)
                elif status.lower() == "pending":
                    query = query.filter(Task.completed == False)

            tasks = query.all()

            task_list = []
            for task in tasks:
                task_dict = {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                }
                task_list.append(task_dict)

            return {
                "success": True,
                "tasks": task_list,
                "count": len(task_list),
                "message": f"Retrieved {len(task_list)} tasks for user"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to list tasks"
            }

    async def complete_task(self, user_id: str, task_id: int) -> Dict:
        """
        MCP tool to mark a task as completed.

        Args:
            user_id: The ID of the user who owns the task
            task_id: The ID of the task to complete

        Returns:
            Dictionary with completion result
        """
        try:
            # Validate user exists
            user = self.db.get(User, user_id)
            if not user:
                return {
                    "success": False,
                    "error": "User not found",
                    "message": "Could not complete task: invalid user"
                }

            # Get the task and verify it belongs to the user
            task = self.db.get(Task, task_id)
            if not task:
                return {
                    "success": False,
                    "error": "Task not found",
                    "message": "Could not complete task: task does not exist"
                }

            if task.user_id != user_id:
                return {
                    "success": False,
                    "error": "Unauthorized",
                    "message": "Could not complete task: access denied"
                }

            # Update task completion status
            task.completed = True
            task.updated_at = datetime.now()
            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{task.title}' marked as completed"
            }
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to complete task"
            }

    async def delete_task(self, user_id: str, task_id: int) -> Dict:
        """
        MCP tool to delete a task.

        Args:
            user_id: The ID of the user who owns the task
            task_id: The ID of the task to delete

        Returns:
            Dictionary with deletion result
        """
        try:
            # Validate user exists
            user = self.db.get(User, user_id)
            if not user:
                return {
                    "success": False,
                    "error": "User not found",
                    "message": "Could not delete task: invalid user"
                }

            # Get the task and verify it belongs to the user
            task = self.db.get(Task, task_id)
            if not task:
                return {
                    "success": False,
                    "error": "Task not found",
                    "message": "Could not delete task: task does not exist"
                }

            if task.user_id != user_id:
                return {
                    "success": False,
                    "error": "Unauthorized",
                    "message": "Could not delete task: access denied"
                }

            # Delete the task
            self.db.delete(task)
            self.db.commit()

            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{task.title}' deleted successfully"
            }
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to delete task"
            }

    async def update_task(self, user_id: str, task_id: int, title: Optional[str] = None,
                         description: Optional[str] = None, completed: Optional[bool] = None) -> Dict:
        """
        MCP tool to update a task.

        Args:
            user_id: The ID of the user who owns the task
            task_id: The ID of the task to update
            title: New title (optional)
            description: New description (optional)
            completed: New completion status (optional)

        Returns:
            Dictionary with update result
        """
        try:
            # Validate user exists
            user = self.db.get(User, user_id)
            if not user:
                return {
                    "success": False,
                    "error": "User not found",
                    "message": "Could not update task: invalid user"
                }

            # Get the task and verify it belongs to the user
            task = self.db.get(Task, task_id)
            if not task:
                return {
                    "success": False,
                    "error": "Task not found",
                    "message": "Could not update task: task does not exist"
                }

            if task.user_id != user_id:
                return {
                    "success": False,
                    "error": "Unauthorized",
                    "message": "Could not update task: access denied"
                }

            # Update task fields if provided
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description
            if completed is not None:
                task.completed = completed

            task.updated_at = datetime.now()
            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{task.title}' updated successfully"
            }
        except Exception as e:
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to update task"
            }