import os
import pandas as pd
from services.image_service import extract_levels_from_image

# Test OCR extraction on a few test images
test_images = [
    "test_images/0dte1.png",
    "test_images/0dte2.png",
    "test_images/bl1.png",
    "test_images/bl2.png"
]

for img in test_images:
    if os.path.exists(img):
        print(f"\n=== Testing {img} ===")
        try:
            levels = extract_levels_from_image(img, debug=True)
            print(f"Found {len(levels)} levels:")
            for level in levels[:3]:  # Show first 3 levels
                print(f"  - {level['name']}: {level['value']} @ {level['ticker']}")
        except Exception as e:
            print(f"Error: {e}")