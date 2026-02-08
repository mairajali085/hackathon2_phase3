import sys
import os

# Add the project root to sys.path so we can import backend modules
sys.path.append(os.getcwd())

try:
    print("Attempting to import Task model...")
    from backend.models.task import Task
    print("Successfully imported Task model.")
except Exception as e:
    print("Caught exception:")
    import traceback
    traceback.print_exc()
