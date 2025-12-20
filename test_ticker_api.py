import requests
import json
import os

# Test the API with one image
test_files = []
for f in os.listdir("test_images"):
    if f.endswith('.png'):
        test_files.append(f)

if test_files:
    # Test with first image
    test_file = test_files[0]
    print(f"Testing with {test_file}")
    
    with open(f"test_images/{test_file}", 'rb') as f:
        files = {'file': (test_file, f, 'image/png')}
        response = requests.post('http://localhost:8001/extract-levels', files=files)
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nFound {len(data)} levels:")
        for level in data[:5]:  # Show first 5
            print(f"  - {level['name']}: {level['value']} @ {level['ticker']}")
    else:
        print(f"Error: {response.status_code} - {response.text}")