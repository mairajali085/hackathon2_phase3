import sys
import traceback

print("Python path:", sys.path)
print("Current directory:", sys.path[0])

try:
    from api.v1.auth import router as auth_router
    print("Direct import from api.v1.auth successful")
except Exception as e:
    print(f"Direct import failed: {e}")
    traceback.print_exc()

try:
    from .api.v1.auth import router as auth_router
    print("Relative import from .api.v1.auth successful")
except Exception as e:
    print(f"Relative import failed: {e}")
    traceback.print_exc()

try:
    import main
    print("Import of main successful")
except Exception as e:
    print(f"Import of main failed: {e}")
    traceback.print_exc()