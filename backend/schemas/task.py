from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime


class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Optional[str] = "medium"  # Options: low, medium, high
    category: Optional[str] = None
    status: Optional[str] = "pending"  # Options: pending, in-progress, completed, cancelled


class TaskUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None
    priority: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None


class TaskResponse(BaseModel):
    id: int
    user_id: str
    title: str
    description: Optional[str]
    completed: bool
    due_date: Optional[datetime] = None
    priority: Optional[str] = "medium"
    category: Optional[str] = None
    status: Optional[str] = "pending"
    created_at: datetime
    updated_at: datetime


class TaskListResponse(BaseModel):
    tasks: list[TaskResponse]
    total: int
    filtered_count: int


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    id: str
    email: str
    name: str


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    user: UserResponse
    token: str


class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if len(v) > 72:
            raise ValueError('Password must not exceed 72 characters')
        return v


class SignupResponse(BaseModel):
    success: bool
    user: UserResponse
    token: str