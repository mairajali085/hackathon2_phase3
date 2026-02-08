#!/usr/bin/env python3
"""
Startup script for the Todo AI Chatbot backend server.

This script initializes the database and starts the FastAPI server with the chat functionality.
"""

import uvicorn
import sys
import os
from pathlib import Path

# Add the backend directory to the path so we can import modules
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

def main():
    """Main entry point for the application."""

    # Set up environment variables if not already set
    if not os.getenv("DATABASE_URL"):
        # Default to SQLite for development
        os.environ["DATABASE_URL"] = "sqlite:///./todo_chatbot.db"

    if not os.getenv("COHERE_API_KEY"):
        print("Warning: COHERE_API_KEY environment variable not set. The chatbot will not work properly without it.")
        print("Please set it with: export COHERE_API_KEY='your-api-key'")

    # Import and create database tables
    try:
        from backend.src.database import create_db_and_tables
        print("Creating/updating database tables...")
        create_db_and_tables()
        print("Database tables created successfully.")
    except Exception as e:
        print(f"Error creating database tables: {e}")
        sys.exit(1)

    # Start the server
    print("Starting Todo AI Chatbot server...")
    print("Visit http://localhost:8000/docs for API documentation")

    uvicorn.run(
        "backend.src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()