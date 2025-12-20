import easyocr
import os

reader = easyocr.Reader(['en'])

# Test OCR on one image
image_path = "test_images/0dte1.png"
if os.path.exists(image_path):
    results = reader.readtext(image_path)
    print(f"OCR Results for {image_path}:")
    for i, (bbox, text, confidence) in enumerate(results):
        print(f"{i}: [{confidence:.2f}] {text}")
else:
    print(f"Image not found: {image_path}")