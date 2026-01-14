import requests
import time

# Wait a moment for the server to start
time.sleep(3)

try:
    response = requests.get("http://localhost:8000/health")
    print(f"Server health check: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test the root endpoint too
    root_response = requests.get("http://localhost:8000/")
    print(f"Root endpoint: {root_response.status_code}")
    print(f"Response: {root_response.json()}")
    
    print("\nServer is running correctly!")
    
except requests.exceptions.ConnectionError:
    print("ERROR: Could not connect to the server. It may not be running on port 8000.")
except Exception as e:
    print(f"Error testing server: {e}")