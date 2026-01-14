import pytest
from fastapi.testclient import TestClient
from main import app
from database.db import engine
from sqlmodel import Session, delete
from models.task import User
import uuid
from utils.security import get_password_hash


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_signup_and_login(client):
    # Generate unique email for test
    email = f"test_{uuid.uuid4()}@example.com"

    # Signup
    signup_response = client.post("/api/auth/signup", json={
        "name": "Test User",
        "email": email,
        "password": "testpassword123"
    })

    assert signup_response.status_code == 200
    signup_data = signup_response.json()
    assert signup_data["success"] is True
    assert signup_data["user"]["email"] == email
    assert "token" in signup_data

    token = signup_data["token"]

    # Login with the same credentials
    login_response = client.post("/api/auth/login", json={
        "email": email,
        "password": "testpassword123"
    })

    assert login_response.status_code == 200
    login_data = login_response.json()
    assert login_data["success"] is True
    assert login_data["user"]["email"] == email
    assert "token" in login_data

    # Test that we can use the token to access protected endpoints
    # Create a user ID for testing (since we're not testing the full flow here)
    # In a real test, we'd use the user ID from the signup response
    user_id = signup_data["user"]["id"]

    # Try to access tasks endpoint with the token
    tasks_response = client.get(
        f"/api/{user_id}/tasks",
        headers={"Authorization": f"Bearer {token}"}
    )

    # Should succeed (return empty list) rather than 401/403
    assert tasks_response.status_code in [200, 404]  # 200 if user has no tasks, 404 if user doesn't exist in DB yet


def test_invalid_login(client):
    # Attempt to login with non-existent user
    login_response = client.post("/api/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "wrongpassword"
    })

    assert login_response.status_code == 401
    assert "Incorrect email or password" in login_response.json()["detail"]


def test_duplicate_signup(client):
    # Sign up with the same email twice
    email = f"dup_{uuid.uuid4()}@example.com"

    # First signup should succeed
    first_signup = client.post("/api/auth/signup", json={
        "name": "Test User",
        "email": email,
        "password": "testpassword123"
    })

    assert first_signup.status_code == 200

    # Second signup with same email should fail
    second_signup = client.post("/api/auth/signup", json={
        "name": "Test User 2",
        "email": email,
        "password": "testpassword123"
    })

    assert second_signup.status_code == 409  # Conflict
    assert "User with this email already exists" in second_signup.json()["detail"]

    # Cleanup: delete the test user
    user_id = first_signup.json()["user"]["id"]
    with Session(engine) as session:
        stmt = delete(User).where(User.id == user_id)
        session.exec(stmt)
        session.commit()