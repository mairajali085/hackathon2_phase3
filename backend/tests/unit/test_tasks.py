import pytest
from fastapi.testclient import TestClient
from main import app
from database.db import engine
from sqlmodel import Session, delete
from models.task import Task, User
import uuid
from utils.security import get_password_hash


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def setup_test_user():
    # Create a test user directly in the database
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash("testpassword123")

    with Session(engine) as session:
        user = User(
            id=user_id,
            email="test@example.com",
            name="Test User",
            hashed_password=hashed_password
        )
        session.add(user)
        session.commit()
        session.refresh(user)

    yield user_id

    # Cleanup: delete test user and their tasks
    with Session(engine) as session:
        # Delete any tasks associated with the user
        stmt = delete(Task).where(Task.user_id == user_id)
        session.exec(stmt)

        # Delete the user
        stmt = delete(User).where(User.id == user_id)
        session.exec(stmt)
        session.commit()


def test_create_and_get_task(client, setup_test_user):
    user_id = setup_test_user

    # First, authenticate to get a token (using the auth endpoints that should exist)
    login_response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })

    assert login_response.status_code == 200
    token = login_response.json()["token"]

    # Create a task
    response = client.post(
        f"/api/{user_id}/tasks",
        json={"title": "Test Task", "description": "Test Description"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "Test Description"

    task_id = data["id"]

    # Get the task
    response = client.get(
        f"/api/{user_id}/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Test Task"


def test_update_task(client, setup_test_user):
    user_id = setup_test_user

    # Authenticate
    login_response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })

    token = login_response.json()["token"]

    # Create a task
    create_response = client.post(
        f"/api/{user_id}/tasks",
        json={"title": "Original Task"},
        headers={"Authorization": f"Bearer {token}"}
    )

    task_id = create_response.json()["id"]

    # Update the task
    response = client.put(
        f"/api/{user_id}/tasks/{task_id}",
        json={"title": "Updated Task", "completed": True},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Task"
    assert data["completed"] is True


def test_delete_task(client, setup_test_user):
    user_id = setup_test_user

    # Authenticate
    login_response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })

    token = login_response.json()["token"]

    # Create a task
    create_response = client.post(
        f"/api/{user_id}/tasks",
        json={"title": "Task to Delete"},
        headers={"Authorization": f"Bearer {token}"}
    )

    task_id = create_response.json()["id"]

    # Delete the task
    response = client.delete(
        f"/api/{user_id}/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["success"] is True

    # Verify the task is gone
    get_response = client.get(
        f"/api/{user_id}/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert get_response.status_code == 404


def test_task_filtering_and_sorting(client, setup_test_user):
    user_id = setup_test_user

    # Authenticate
    login_response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })

    token = login_response.json()["token"]

    # Create multiple tasks
    client.post(
        f"/api/{user_id}/tasks",
        json={"title": "Completed Task", "completed": True},
        headers={"Authorization": f"Bearer {token}"}
    )

    client.post(
        f"/api/{user_id}/tasks",
        json={"title": "Pending Task", "completed": False},
        headers={"Authorization": f"Bearer {token}"}
    )

    # Test filtering by status
    response = client.get(
        f"/api/{user_id}/tasks?status=pending",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    pending_tasks = [task for task in data["tasks"] if task["completed"] == False]
    assert len(data["tasks"]) == len(pending_tasks)

    # Test filtering by completed
    response = client.get(
        f"/api/{user_id}/tasks?status=completed",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    completed_tasks = [task for task in data["tasks"] if task["completed"] == True]
    assert len(data["tasks"]) == len(completed_tasks)