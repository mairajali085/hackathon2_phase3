from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime, timezone
import sys
import os

# Add the backend directory to the path to allow absolute imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    # Try absolute imports first (when running as a module from project root or directly)
    from database.db import get_session
    from api.deps import get_current_user  # Absolute import from api package
    from models.task import Task, TaskCreate, TaskUpdate
    from schemas.task import TaskCreateRequest, TaskUpdateRequest, TaskResponse, TaskListResponse
except ImportError:
    try:
        # Try relative imports (when running as a module from project root)
        from ..database.db import get_session
        from ..deps import get_current_user  # Relative import from api package
        from ..models.task import Task, TaskCreate, TaskUpdate
        from ..schemas.task import TaskCreateRequest, TaskUpdateRequest, TaskResponse, TaskListResponse
    except ImportError:
        # Last resort: direct import
        from backend.database.db import get_session
        from backend.api.deps import get_current_user
        from backend.models.task import Task, TaskCreate, TaskUpdate
        from backend.schemas.task import TaskCreateRequest, TaskUpdateRequest, TaskResponse, TaskListResponse

import logging

# Initialize rate limiter for this module
limiter = Limiter(key_func=get_remote_address)

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/{user_id}/tasks", tags=["tasks"])


@router.get("", response_model=TaskListResponse)
@limiter.limit("30/minute")  # 30 requests per minute per IP for task listing
def get_tasks(
    request: Request,
    user_id: str,
    status_filter: Optional[str] = Query(None, alias="status"),
    sort_by: Optional[str] = Query(None, alias="sort"),
    order: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all tasks for a specific user with optional filtering and sorting.
    """
    logger.info(f"Fetching tasks for user {user_id} with filters: status={status_filter}, sort={sort_by}, order={order}")

    # Verify that the user_id in the path matches the authenticated user
    if current_user["sub"] != user_id:
        logger.warning(f"Unauthorized access attempt to user {user_id}'s tasks by user {current_user['sub']}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this user"
        )

    # Build the query
    query = select(Task).where(Task.user_id == user_id)

    # Apply status filter
    if status_filter and status_filter.lower() != "all":
        if status_filter.lower() == "pending":
            query = query.where(Task.completed == False)
        elif status_filter.lower() == "completed":
            query = query.where(Task.completed == True)

    # Apply sorting
    if sort_by:
        if sort_by.lower() == "title":
            if order and order.lower() == "asc":
                query = query.order_by(Task.title.asc())
            else:
                query = query.order_by(Task.title.desc())
        elif sort_by.lower() == "created":
            if order and order.lower() == "asc":
                query = query.order_by(Task.created_at.asc())
            else:
                query = query.order_by(Task.created_at.desc())

    # Execute query
    tasks = session.exec(query).all()

    # Prepare response
    task_responses = []
    for task in tasks:
        task_responses.append(TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            due_date=task.due_date,
            priority=task.priority,
            category=task.category,
            status=task.status,
            created_at=task.created_at,
            updated_at=task.updated_at
        ))

    logger.info(f"Successfully fetched {len(task_responses)} tasks for user {user_id}")
    return TaskListResponse(
        tasks=task_responses,
        total=len(task_responses),
        filtered_count=len(task_responses)
    )


@router.post("", response_model=TaskResponse)
@limiter.limit("20/minute")  # 20 task creation requests per minute per IP
def create_task(
    request: Request,
    user_id: str,
    task_request: TaskCreateRequest,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new task for the specified user.
    """
    logger.info(f"Creating new task for user {user_id}")

    # Verify that the user_id in the path matches the authenticated user
    if current_user["sub"] != user_id:
        logger.warning(f"Unauthorized task creation attempt for user {user_id} by user {current_user['sub']}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this user"
        )

    # Create the task
    task = Task(
        title=task_request.title,
        description=task_request.description,
        completed=False,
        user_id=user_id,
        due_date=task_request.due_date,
        priority=task_request.priority,
        category=task_request.category,
        status=task_request.status
    )

    session.add(task)
    session.commit()
    session.refresh(task)

    logger.info(f"Successfully created task {task.id} for user {user_id}")
    return TaskResponse(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        due_date=task.due_date,
        priority=task.priority,
        category=task.category,
        status=task.status,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


@router.get("/{task_id}", response_model=TaskResponse)
@limiter.limit("30/minute")  # 30 requests per minute per IP for getting specific tasks
def get_task(
    request: Request,
    user_id: str,
    task_id: int,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific task by ID.
    """
    logger.info(f"Fetching task {task_id} for user {user_id}")

    # Verify that the user_id in the path matches the authenticated user
    if current_user["sub"] != user_id:
        logger.warning(f"Unauthorized access attempt to user {user_id}'s task {task_id} by user {current_user['sub']}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this user"
        )

    # Get the task
    task = session.get(Task, task_id)

    if not task:
        logger.warning(f"Task {task_id} not found for user {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if task.user_id != user_id:
        logger.warning(f"User {user_id} attempted to access task {task_id} belonging to user {task.user_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this task"
        )

    logger.info(f"Successfully fetched task {task_id} for user {user_id}")
    return TaskResponse(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        due_date=task.due_date,
        priority=task.priority,
        category=task.category,
        status=task.status,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


@router.put("/{task_id}", response_model=TaskResponse)
@limiter.limit("15/minute")  # 15 update requests per minute per IP
def update_task(
    request: Request,
    user_id: str,
    task_id: int,
    task_update: TaskUpdateRequest,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update a task completely.
    """
    logger.info(f"Updating task {task_id} for user {user_id}")

    # Verify that the user_id in the path matches the authenticated user
    if current_user["sub"] != user_id:
        logger.warning(f"Unauthorized update attempt for user {user_id}'s task {task_id} by user {current_user['sub']}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this user"
        )

    # Get the task
    task = session.get(Task, task_id)

    if not task:
        logger.warning(f"Task {task_id} not found for user {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if task.user_id != user_id:
        logger.warning(f"User {user_id} attempted to update task {task_id} belonging to user {task.user_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this task"
        )

    # Update the task
    original_title = task.title
    original_description = task.description
    original_completed = task.completed

    if task_update.title is not None:
        task.title = task_update.title
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.completed is not None:
        task.completed = task_update.completed
    if task_update.due_date is not None:
        task.due_date = task_update.due_date
    if task_update.priority is not None:
        task.priority = task_update.priority
    if task_update.category is not None:
        task.category = task_update.category
    if task_update.status is not None:
        task.status = task_update.status

    task.updated_at = datetime.now(timezone.utc)

    session.add(task)
    session.commit()
    session.refresh(task)

    logger.info(f"Successfully updated task {task_id} for user {user_id}. Changes: title='{original_title}'->'{task.title}', completed={original_completed}->{task.completed}")
    return TaskResponse(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        due_date=task.due_date,
        priority=task.priority,
        category=task.category,
        status=task.status,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


@router.patch("/{task_id}/complete", response_model=TaskResponse)
@limiter.limit("20/minute")  # 20 completion toggle requests per minute per IP
def toggle_task_completion(
    request: Request,
    user_id: str,
    task_id: int,
    request_data: TaskUpdateRequest,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Toggle the completion status of a task.
    """
    logger.info(f"Updating completion status for task {task_id} for user {user_id}")

    # Verify that the user_id in the path matches the authenticated user
    if current_user["sub"] != user_id:
        logger.warning(f"Unauthorized completion update attempt for user {user_id}'s task {task_id} by user {current_user['sub']}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this user"
        )

    # Get the task
    task = session.get(Task, task_id)

    if not task:
        logger.warning(f"Task {task_id} not found for user {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if task.user_id != user_id:
        logger.warning(f"User {user_id} attempted to update completion status for task {task_id} belonging to user {task.user_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this task"
        )

    # Update the completion status
    original_completed = task.completed
    task.completed = request_data.completed if request_data.completed is not None else task.completed
    task.updated_at = datetime.now(timezone.utc)

    session.add(task)
    session.commit()
    session.refresh(task)

    logger.info(f"Successfully updated completion status for task {task_id} for user {user_id}. Changed from {original_completed} to {task.completed}")
    return TaskResponse(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        due_date=task.due_date,
        priority=task.priority,
        category=task.category,
        status=task.status,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


@router.delete("/{task_id}")
@limiter.limit("10/minute")  # 10 deletion requests per minute per IP
def delete_task(
    request: Request,
    user_id: str,
    task_id: int,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete a task.
    """
    logger.info(f"Deleting task {task_id} for user {user_id}")

    # Verify that the user_id in the path matches the authenticated user
    if current_user["sub"] != user_id:
        logger.warning(f"Unauthorized deletion attempt for user {user_id}'s task {task_id} by user {current_user['sub']}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this user"
        )

    # Get the task
    task = session.get(Task, task_id)

    if not task:
        logger.warning(f"Task {task_id} not found for user {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if task.user_id != user_id:
        logger.warning(f"User {user_id} attempted to delete task {task_id} belonging to user {task.user_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this task"
        )

    # Delete the task
    session.delete(task)
    session.commit()

    logger.info(f"Successfully deleted task {task_id} for user {user_id}")
    return {"success": True, "message": "Task deleted successfully"}