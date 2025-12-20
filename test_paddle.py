from paddleocr import PaddleOCR
import cv2
import numpy as np

def process_chart_with_paddle(image_path):
    # Initialize PaddleOCR
    # lang='en' handles numbers and English text
    # use_textline_orientation=True helps if the chart is slightly rotated
    ocr = PaddleOCR(use_textline_orientation=True, lang='en') 
    
    # Run OCR
    result = ocr.ocr(image_path, cls=True)
    
    extracted_data = []

    # Paddle returns a list of results. Usually result[0] is the page.
    if result and result[0]:
        for line in result[0]:
            # Structure: [ [ [x1,y1], [x2,y2], [x3,y3], [x4,y4] ], (text, confidence) ]
            box = line[0]
            text, confidence = line[1]
            
            # Filter low confidence garbage
            if confidence < 0.80:
                continue

            # Calculate Center X and Center Y (Crucial for your column logic)
            # Box points: 0=top-left, 1=top-right, 2=bottom-right, 3=bottom-left
            x_center = (box[0][0] + box[1][0]) / 2
            y_center = (box[0][1] + box[3][1]) / 2
            
            extracted_data.append({
                "text": text,
                "x": int(x_center),
                "y": int(y_center),
                "confidence": round(confidence, 2)
            })

    # Sort by Y (top to bottom) then X (left to right) to mimic reading order
    extracted_data.sort(key=lambda k: (k['y'], k['x']))
    
    return extracted_data

# --- TEST RUN ---
if __name__ == "__main__":
    # Replace with one of your actual image paths
    img_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\test_images\2025-10-03_125021.png" 
    
    try:
        data = process_chart_with_paddle(img_path)
        
        print(f"Found {len(data)} text elements.")
        print("-" * 50)
        print(f"{'Text':<20} | {'X-Pos':<8} | {'Y-Pos':<8} | {'Conf'}")
        print("-" * 50)
        
        for item in data:
            print(f"{item['text']:<20} | {item['x']:<8} | {item['y']:<8} | {item['confidence']}")
            
            # DEBUG CHECK: Look for your missing labels
            if "GEX" in item['text']:
                print(f"   >>> FOUND GEX LABEL AT X: {item['x']}")

    except Exception as e:
        print(f"Error: {e}")