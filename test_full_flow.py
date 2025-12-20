"""Complete test of SPY image processing through the full flow"""
import sys
sys.path.insert(0, r'd:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7)\packages\analysis-service')

from services.image_service import extract_levels_from_image

# Path to the SPY image
image_path = r"C:\Users\Cameron\.gemini\antigravity\brain\c9a52aee-6589-4bcc-a3f6-7e74eefbf5c2\uploaded_image_1766174500782.png"

print("=" * 70)
print("TESTING FULL IMAGE PROCESSING FLOW")
print("=" * 70)

# Read the image as bytes
with open(image_path, 'rb') as f:
    image_bytes = f.read()

print(f"Loaded {len(image_bytes)} bytes from {image_path}")

levels = extract_levels_from_image(image_bytes)

print("\n" + "=" * 70)
print("EXTRACTED LEVELS:")
print("=" * 70)
for level in levels:
    print(f"  {level['name']:15} | Ticker: {level['ticker']:5} | Value: {level['value']}")
    
print(f"\nTotal levels: {len(levels)}")

# Count by ticker
from collections import Counter
ticker_counts = Counter(level['ticker'] for level in levels)
print(f"By ticker: {dict(ticker_counts)}")
