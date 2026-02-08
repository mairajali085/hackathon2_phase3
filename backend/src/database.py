"""
Database Connection Setup for Todo AI Chatbot

This module sets up the database connection and session dependencies
for the application, including the new conversation and message models.
"""

from sqlmodel import create_engine, Session
from typing import Generator
import os
import sys
from pathlib import Path

# Add the backend directory to the path to ensure imports work
backend_dir = Path(__file__).parent.parent.absolute()
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

try:
    from models.task import User, Task  # Import existing models
    from models.conversation import Conversation  # Import new models
    from models.message import Message  # Import new models
except ImportError:
    try:
        from .models.task import User, Task  # Import existing models
        from .models.conversation import Conversation  # Import new models
        from .models.message import Message  # Import new models
    except ImportError:
        from ..models.task import User, Task  # Import existing models
        from ..models.conversation import Conversation  # Import new models
        from ..models.message import Message  # Import new models

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todo_app.db")

# Create engine
engine = create_engine(DATABASE_URL, echo=False)

def create_db_and_tables():
    """
    Create database tables for all models.
    This includes existing models from Phase II and new models for chatbot.
    """
    # Import models to ensure they are registered with SQLModel metadata
    try:
        from models.task import User, Task  # Import existing models
        from models.conversation import Conversation  # Import new models
        from models.message import Message  # Import new models
    except ImportError:
        try:
            from .models.task import User, Task  # Import existing models
            from .models.conversation import Conversation  # Import new models
            from .models.message import Message  # Import new models
        except ImportError:
            from ..models.task import User, Task  # Import existing models
            from ..models.conversation import Conversation  # Import new models
            from ..models.message import Message  # Import new models

    from sqlmodel import SQLModel
    SQLModel.metadata.create_all(engine)

# Dependency for database session
def get_session() -> Generator[Session, None, None]:
    """
    Generator function to provide database sessions to FastAPI endpoints.

    Yields:
        Session: Database session for the request
    """
    with Session(engine) as session:
        yield session

# Type alias for dependency injection
SessionDep = get_session