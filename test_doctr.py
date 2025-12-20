"""
Test DocTR OCR on trading chart image
Following instructions from 12-CONTEXT.md
"""
from doctr.io import DocumentFile
from doctr.models import ocr_predictor
import os

def test_doctr_ocr(image_path):
    print("=" * 80)
    print("TESTING DocTR OCR")
    print("=" * 80)
    print(f"\nImage: {image_path}")
    
    if not os.path.exists(image_path):
        print(f"ERROR: Image not found at {image_path}")
        return
    
    # Load image
    print("\n1. Loading image...")
    img = DocumentFile.from_images(image_path)
    print(f"   Image loaded: {img[0].shape}")
    
    # Load model (pretrained=True downloads the model locally once)
    print("\n2. Loading DocTR model (this may take time on first run)...")
    model = ocr_predictor(det_arch='db_resnet50', reco_arch='crnn_vgg16_bn', pretrained=True)
    print("   Model loaded!")
    
    # Run OCR
    print("\n3. Running OCR...")
    result = model(img)
    print("   OCR complete!")
    
    # Extract Data
    print("\n4. Extracting text and coordinates...")
    json_output = result.export()
    height, width = img[0].shape[:2]  # Get image dimensions for coordinate conversion
    
    extracted_data = []
    
    for page in json_output['pages']:
        for block in page['blocks']:
            for line in block['lines']:
                for word in line['words']:
                    text = word['value']
                    # box is [xmin, ymin, xmax, ymax] (relative 0-1)
                    xmin, ymin = word['geometry'][0]
                    xmax, ymax = word['geometry'][1]
                    
                    # Convert to absolute pixels for your column logic
                    abs_x = int((xmin + xmax) / 2 * width)
                    abs_y = int((ymin + ymax) / 2 * height)
                    
                    extracted_data.append({
                        "text": text, 
                        "x": abs_x, 
                        "y": abs_y,
                        "conf": word['confidence']
                    })
    
    print(f"   Total text elements detected: {len(extracted_data)}")
    
    # Analysis
    print("\n5. Analysis:")
    print("-" * 80)
    
    # Count text elements
    print(f"Total text elements: {len(extracted_data)}")
    
    # Count numbers (potential price levels)
    numbers = [d for d in extracted_data if any(c.isdigit() for c in d['text'])]
    print(f"Numbers detected: {len(numbers)}")
    
    # Look for level names (GEX, BL, etc.)
    gex_count = sum(1 for d in extracted_data if 'GEX' in d['text'].upper())
    bl_count = sum(1 for d in extracted_data if 'BL' in d['text'].upper() or 'BLIND' in d['text'].upper())
    
    print(f"GEX mentions: {gex_count}")
    print(f"BL/Blind Spot mentions: {bl_count}")
    
    # Show high confidence detections
    high_conf = [d for d in extracted_data if d['conf'] > 0.8]
    print(f"High confidence (>0.8): {len(high_conf)}")
    
    # Sample of detected text
    print(f"\nSample text (first 20):")
    for i, item in enumerate(extracted_data[:20]):
        print(f"  {i+1}. '{item['text']}' at ({item['x']}, {item['y']}) conf={item['conf']:.2f}")
    
    print("\n" + "=" * 80)
    print("DocTR TEST COMPLETE")
    print("=" * 80)
    
    return extracted_data

if __name__ == "__main__":
    # Test with your image
    img_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\test_images\2025-10-03_125021.png"
    
    results = test_doctr_ocr(img_path)
    
    if results:
        print(f"\n✅ DocTR detected {len(results)} text elements")
        print(f"   Compare to Tesseract: ~30 elements")
        print(f"   If DocTR > Tesseract, we should integrate it!")
