import sys
import os

# Add the current directory to the path
sys.path.insert(0, '.')

print("Testing direct app import and run...")

# Import the app directly
from main import app

# Print some info about the app
print(f"App title: {app.title}")
print(f"App routes: {len(app.routes)}")

# Try to run it
import uvicorn
print("Starting server...")
uvicorn.run(app, host="127.0.0.1", port=8004)