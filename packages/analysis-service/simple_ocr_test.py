"""
Simple OCR test to understand why full names are not being retrieved.
"""
import os
import sys

# Try to import required packages
try:
    import cv2
    import numpy as np
    import io
    from PIL import Image
    import pytesseract
    import pandas as pd
    print("All required packages imported successfully")
except ImportError as e:
    print(f"Import error: {e}")
    print("Please install required packages: pip install opencv-python pillow pytesseract pandas")
    sys.exit(1)

# Test with sample image
image_path = 'test_images/2025-10-03_125021.png'
if not os.path.exists(image_path):
    print(f"Image not found: {image_path}")
    sys.exit(1)

print(f"\nTesting OCR on {image_path}...")

# Load image
with open(image_path, 'rb') as f:
    image_bytes = f.read()

image = Image.open(io.BytesIO(image_bytes))
print(f"Image format: {image.format}, size: {image.size}")

# Get raw OCR data
print("\nPerforming OCR...")
ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DATAFRAME)
print(f"OCR data shape: {ocr_data.shape}")

# Show first 50 entries
print("\nFirst 50 OCR entries:")
print(ocr_data.head(50)[['text', 'conf', 'left', 'top', 'width', 'height']])

# Filter out low confidence and empty text
filtered_data = ocr_data[(ocr_data.conf > 60) & (ocr_data.text.str.strip() != '')]
print(f"\nFiltered data shape (conf > 60): {filtered_data.shape}")

# Show all filtered text
print("\nAll filtered OCR text:")
for idx, row in filtered_data.iterrows():
    print(f"  Text: '{row['text']}', Conf: {row['conf']}, Pos: ({row['left']}, {row['top']}), Size: ({row['width']}x{row['height']})")

# Find potential prices
price_pattern = r'^\d+\.\d+$'
prices = filtered_data[filtered_data.text.str.match(price_pattern, na=False)]
print(f"\nFound {len(prices)} potential prices:")
for idx, row in prices.iterrows():
    print(f"  Price: {row['text']} at ({row['left']}, {row['top']})")
    
    # Look for text to the left
    nearby_text = filtered_data[
        (filtered_data.left < row.left) &
        (filtered_data.left > row.left - 500) &
        (filtered_data.top >= row.top - 20) &
        (filtered_data.top <= row.top + 20)
    ].sort_values('left')
    
    if not nearby_text.empty:
        name = ' '.join(nearby_text.text.values)
        print(f"    Nearby text: '{name}'")
    else:
        print("    No nearby text found")

# Try different OCR configurations
print("\n\nTrying different OCR configurations...")
configs = [
    '--psm 6',  # Assume uniform block of text
    '--psm 11', # Sparse text
    '--psm 3',  # Fully automatic page segmentation
]

for config in configs:
    print(f"\nTrying config: {config}")
    try:
        ocr_data_alt = pytesseract.image_to_data(image, config=config, output_type=pytesseract.Output.DATAFRAME)
        filtered_alt = ocr_data_alt[(ocr_data_alt.conf > 60) & (ocr_data_alt.text.str.strip() != '')]
        print(f"  Found {len(filtered_alt)} text items")
        
        # Show first 10 items
        for idx, row in filtered_alt.head(10).iterrows():
            print(f"    '{row['text']}' at ({row['left']}, {row['top']})")
    except Exception as e:
        print(f"  Error with config {config}: {e}")