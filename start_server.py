import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set environment variable for Cohere API key
os.environ.setdefault('COHERE_API_KEY', 'fake-key-for-development')

if __name__ == "__main__":
    import uvicorn

    # Change to the backend directory to ensure proper imports
    os.chdir(project_root / "backend")

    # Add backend to the path as well
    sys.path.insert(0, str(project_root / "backend"))

    # Run the application
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8005,
        reload=True,
        reload_dirs=["."]
    )