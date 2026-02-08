from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, DateTime, Integer


class TaskBase(SQLModel):
    title: str = Field(sa_column=Column(String(200), nullable=False))
    description: Optional[str] = Field(sa_column=Column(Text))
    completed: bool = Field(default=False)
    user_id: str = Field(sa_column=Column(String, index=True))
    due_date: Optional[datetime] = Field(sa_column=Column(DateTime))
    priority: Optional[str] = Field(sa_column=Column(String(20)), default="medium")
    category: Optional[str] = Field(sa_column=Column(String(50)))
    status: Optional[str] = Field(sa_column=Column(String(20)), default="pending")


class Task(TaskBase, table=True):
    __tablename__ = "tasks"
    __table_args__ = {'extend_existing': True}

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TaskCreate(TaskBase):
    pass


class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None
    priority: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None


class UserBase(SQLModel):
    email: str = Field(sa_column=Column(String, unique=True, index=True))
    name: str = Field(sa_column=Column(String))


class User(UserBase, table=True):
    __tablename__ = "users"
    __table_args__ = {'extend_existing': True}

    id: Optional[str] = Field(default=None, primary_key=True, index=True)
    hashed_password: str = Field(sa_column=Column(String, nullable=False))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))