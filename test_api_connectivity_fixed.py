#!/usr/bin/env python3
\"\"\"
Test script to verify the Firebase Image Levels Analyzer API is running
\"\"\"

import requests
import json

def test_server_health():
    \"\"\"Test if the server is running and healthy\"\"\"
    try:
        response = requests.get(\"http://127.0.0.1:8000/health\")
        if response.status_code == 200:
            print(\"✅ Server is running and healthy\")
            return True
        else:
            print(f\"❌ Server returned status code: {response.status_code}\")
            return False
    except requests.exceptions.ConnectionError:
        print(\"❌ Cannot connect to server. Make sure the server is running on port 8000\")
        return False
    except Exception as e:
        print(f\"❌ Error testing server: {e}\")
        return False

def test_api_endpoints():
    \"\"\"Test if the main API endpoints are accessible\"\"\"
    endpoints = [
        (\"GET\", \"/\", \"Root endpoint\"),
        (\"GET\", \"/health\", \"Health check\"),
        (\"POST\", \"/api/upload\", \"Upload endpoint\"),
        (\"GET\", \"/api/levels/{date}\", \"Get levels endpoint\"),
        (\"POST\", \"/api/grouping/{date}\", \"Grouping endpoint\"),
        (\"POST\", \"/api/analyze\", \"Analysis endpoint\")
    ]
    
    print(\"\\nTesting API endpoints:\")
    print(\"=\" * 40)
    
    for method, endpoint, description in endpoints:
        # Skip endpoints with path parameters for this basic test
        if \"{date}\" not in endpoint:
            try:
                if method == \"GET\":
                    response = requests.get(f\"http://127.0.0.1:8000{endpoint}\")
                elif method == \"POST\":
                    response = requests.post(f\"http://127.0.0.1:8000{endpoint}\")
                
                status = \"✅\" if response.status_code < 400 else \"❌\"
                print(f\"{status} {method} {endpoint:<20} - {description}\")
            except Exception as e:
                print(f\"❌ {method} {endpoint:<20} - {description} (Error: {type(e).__name__})\")
        else:
            print(f\"🔄 {method} {endpoint:<20} - {description} (Requires parameters)\")

def main():
    \"\"\"Main test function\"\"\"
    print(\"Firebase Image Levels Analyzer - API Test\")
    print(\"=\" * 50)
    
    # Test server health
    if test_server_health():
        # Test API endpoints
        test_api_endpoints()
        
        print(\"\\n🎉 All tests completed!\")
        print(\"\\nTo process all images, run:\")
        print(\"  python process_all_images.py\")
    else:
        print(\"\\n⚠️  Server is not accessible. Please start the server first:\")
        print(\"  1. Open a terminal in the analysis-service directory\")
        print(\"  2. Run: python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000\")

if __name__ == \"__main__\":
    main()