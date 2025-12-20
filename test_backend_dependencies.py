import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'packages', 'analysis-service'))

print("Testing backend dependencies...")

try:
    import pytesseract
    print("✓ pytesseract imported successfully")
    print(f"  Tesseract path: {pytesseract.pytesseract.tesseract_cmd if hasattr(pytesseract, 'pytesseract') else 'Not set'}")
except ImportError as e:
    print(f"✗ pytesseract import failed: {e}")

try:
    import cv2
    print("✓ OpenCV imported successfully")
    print(f"  Version: {cv2.__version__}")
except ImportError as e:
    print(f"✗ OpenCV import failed: {e}")

try:
    import numpy as np
    print("✓ NumPy imported successfully")
    print(f"  Version: {np.__version__}")
except ImportError as e:
    print(f"✗ NumPy import failed: {e}")

try:
    from PIL import Image
    print("✓ PIL (Pillow) imported successfully")
except ImportError as e:
    print(f"✗ PIL (Pillow) import failed: {e}")

print("\nTesting FastAPI app import...")
try:
    from main import app
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'packages', 'analysis-service'))
    print("✓ FastAPI app import preparation done")
except Exception as e:
    print(f"✗ FastAPI app import preparation failed: {e}")

print("\nTesting image service...")
try:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'packages', 'analysis-service', 'services'))
    import image_service
    print("✓ Image service imported successfully")
except Exception as e:
    print(f"✗ Image service import failed: {e}")

print("\nDependency test complete.")