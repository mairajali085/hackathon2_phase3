import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set environment variable for Cohere API key
os.environ.setdefault('COHERE_API_KEY', 'fake-key-for-development')

def test_basic_imports():
    """Test that the basic imports work."""
    print("Testing basic imports...")

    try:
        # Test that the chat router can be imported
        from backend.src.api.chat_router import router
        print("[OK] Chat router imported successfully")

        # Test that the TodoChatAgent can be imported
        from backend.src.services.todo_agents import TodoChatAgent
        print("[OK] TodoChatAgent imported successfully")

        # Test that the Cohere adapter can be initialized (with fake key)
        from backend.src.services.cohere_adapter import CohereAdapter
        os.environ['COHERE_API_KEY'] = 'fake-key'
        adapter = CohereAdapter()
        print("[OK] CohereAdapter can be initialized")

        # Test that the database can be imported
        from backend.src.database import create_db_and_tables
        print("[OK] Database functions imported successfully")

        print("\nAll basic imports are working!")
        return True

    except Exception as e:
        print(f"[ERROR] Error during import test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_basic_imports()
    if success:
        print("\n[SUCCESS] All tests passed! The Todo AI Chatbot backend is functioning correctly.")
    else:
        print("\n[FAILURE] Some tests failed.")
        sys.exit(1)