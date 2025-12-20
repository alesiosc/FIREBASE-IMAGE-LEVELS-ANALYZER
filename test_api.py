import urllib.request
import json

try:
    print("Testing the /api/test-ocr endpoint...")
    with urllib.request.urlopen('http://127.0.0.1:8000/api/test-ocr') as response:
        result = response.read().decode('utf-8')
        print("Response from server:")
        print(result)
        
        # Try to parse as JSON and pretty print
        try:
            parsed_result = json.loads(result)
            print("\nParsed JSON response:")
            print(json.dumps(parsed_result, indent=2))
        except json.JSONDecodeError:
            print("\nResponse is not valid JSON")
            
except urllib.error.URLError as e:
    print(f"Error connecting to server: {e}")
    print("Make sure the FastAPI server is running on port 8000")
except Exception as e:
    print(f"Unexpected error: {e}")