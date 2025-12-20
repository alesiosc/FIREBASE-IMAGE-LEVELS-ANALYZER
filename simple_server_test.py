import requests

try:
    response = requests.get("http://127.0.0.1:8000/health")
    if response.status_code == 200:
        print("Server is running!")
        print(response.json())
    else:
        print(f"Server returned status: {response.status_code}")
except Exception as e:
    print(f"Cannot connect to server: {e}")
    print("Please start the server first:")
    print("cd packages/analysis-service")
    print("python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")