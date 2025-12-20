"""Quick test to see what OCR extracts from the SPY image"""
import sys
sys.path.insert(0, r'd:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7)\packages\analysis-service')

import pytesseract
import pandas as pd
from PIL import Image
import cv2
import numpy as np
import re

# Path to the SPY image (the user uploaded one)
image_path = r"C:\Users\Cameron\.gemini\antigravity\brain\c9a52aee-6589-4bcc-a3f6-7e74eefbf5c2\uploaded_image_1766174500782.png"

# Load and preprocess
image = cv2.imread(image_path)
if image is None:
    print(f"Could not load image from {image_path}")
    sys.exit(1)

# Scale up 2x like the actual code does
scaled = cv2.resize(image, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

# Convert to grayscale
gray = cv2.cvtColor(scaled, cv2.COLOR_BGR2GRAY)

# Apply threshold
_, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# Run OCR
ocr_data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DATAFRAME)

# Filter for high confidence text
text_data = ocr_data[(ocr_data.conf > 30) & (ocr_data.text.str.strip() != '')]

print("=" * 60)
print("ALL OCR TEXT EXTRACTED:")
print("=" * 60)
for _, row in text_data.iterrows():
    print(f"  [{row['conf']:.0f}%] y={row['top']:4d}: '{row['text']}'")

print("\n" + "=" * 60)
print("SEARCHING FOR TICKER PATTERNS:")
print("=" * 60)

# Look for ticker in brackets
ticker_pattern = r'\(([A-Za-z]{2,3})(?:[A-Za-z]\d+)?\)'

for _, row in text_data.iterrows():
    text = row['text'].strip()
    match = re.search(ticker_pattern, text, re.IGNORECASE)
    if match:
        print(f"  FOUND TICKER: {match.group(1).upper()} from text '{text}'")

# Also try looking for SPY without brackets
print("\n" + "=" * 60)
print("SEARCHING FOR 'SPY' IN ANY TEXT:")
print("=" * 60)
for _, row in text_data.iterrows():
    text = row['text'].strip().upper()
    if 'SPY' in text or 'S P Y' in text or '5PY' in text:
        print(f"  FOUND SPY-like text: '{row['text']}' at y={row['top']}")
