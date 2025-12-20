"""
Test Tesseract with Table Sectioning Approach
Based on user's key insight: "sectioning off the parts using columns and rows worked last time"
"""
import cv2
import numpy as np
import pytesseract
from PIL import Image

def detect_column_separators(image_gray):
    """
    Detect vertical column separators by analyzing vertical pixel projections
    Returns list of x-coordinates where columns start/end
    """
    height, width = image_gray.shape
    
    # Calculate vertical projection (sum of black pixels in each column)
    vertical_projection = np.sum(image_gray == 0, axis=0)
    
    # Smooth the projection to reduce noise
    kernel_size = 5
    vertical_projection = np.convolve(vertical_projection, np.ones(kernel_size)/kernel_size, mode='same')
    
    # Find columns with very few black pixels (white space separators)
    threshold = height * 0.1  # Less than 10% of column has text
    separator_candidates = vertical_projection < threshold
    
    # Find continuous regions of white space
    separators = []
    in_separator = False
    separator_start = 0
    
    for x in range(width):
        if separator_candidates[x] and not in_separator:
            separator_start = x
            in_separator = True
        elif not separator_candidates[x] and in_separator:
            # End of separator region
            separator_center = (separator_start + x) // 2
            separators.append(separator_center)
            in_separator = False
    
    return separators

def detect_row_separators(image_gray):
    """
    Detect horizontal row separators by analyzing horizontal pixel projections
    Returns list of y-coordinates where rows start/end
    """
    height, width = image_gray.shape
    
    # Calculate horizontal projection (sum of black pixels in each row)
    horizontal_projection = np.sum(image_gray == 0, axis=1)
    
    # Smooth the projection
    kernel_size = 3
    horizontal_projection = np.convolve(horizontal_projection, np.ones(kernel_size)/kernel_size, mode='same')
    
    # Find rows with very few black pixels (white space separators)
    threshold = width * 0.05  # Less than 5% of row has text
    separator_candidates = horizontal_projection < threshold
    
    # Find continuous regions of white space (at least 10 pixels)
    separators = []
    in_separator = False
    separator_start = 0
    min_separator_height = 10
    
    for y in range(height):
        if separator_candidates[y] and not in_separator:
            separator_start = y
            in_separator = True
        elif not separator_candidates[y] and in_separator:
            # End of separator region
            if (y - separator_start) >= min_separator_height:
                separator_center = (separator_start + y) // 2
                separators.append(separator_center)
            in_separator = False
    
    return separators

def create_table_grid(image_gray, column_seps, row_seps):
    """
    Create grid of cells based on detected separators
    Returns list of (x, y, w, h) rectangles for each cell
    """
    height, width = image_gray.shape
    
    # Add image boundaries to separators
    column_boundaries = [0] + column_seps + [width]
    row_boundaries = [0] + row_seps + [height]
    
    cells = []
    for i in range(len(row_boundaries) - 1):
        for j in range(len(column_boundaries) - 1):
            x = column_boundaries[j]
            y = row_boundaries[i]
            w = column_boundaries[j + 1] - x
            h = row_boundaries[i + 1] - y
            
            # Only include cells with reasonable size
            if w > 20 and h > 10:
                cells.append((x, y, w, h))
    
    return cells

def ocr_cell(image, cell_rect, psm=7):
    """
    OCR a single table cell
    PSM 7 = single text line (good for table cells)
    """
    x, y, w, h = cell_rect
    cell_img = image[y:y+h, x:x+w]
    
    # Additional preprocessing for small cell
    # Scale up the cell for better recognition
    scale_factor = 3
    cell_img = cv2.resize(cell_img, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_CUBIC)
    
    # Apply binary threshold
    cell_img = cv2.threshold(cell_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    
    # OCR configuration for single line
    config = f'--oem 3 --psm {psm}'
    
    # Run OCR
    data = pytesseract.image_to_data(cell_img, config=config, output_type=pytesseract.Output.DICT)
    
    # Extract text with confidence
    results = []
    for i, text in enumerate(data['text']):
        conf = data['conf'][i]
        if conf > 30 and text.strip():
            results.append({'text': text.strip(), 'conf': conf})
    
    return results

def test_table_sectioning(image_path):
    """
    Main test function - apply table sectioning approach
    """
    print("=" * 80)
    print("TESTING TESSERACT WITH TABLE SECTIONING")
    print("=" * 80)
    print(f"\nImage: {image_path}\n")
    
    # Load image
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    print(f"Image size: {gray.shape[1]} x {gray.shape[0]}")
    
    # Step 1: Detect column separators
    print("\n1. Detecting column separators...")
    column_seps = detect_column_separators(gray)
    print(f"   Found {len(column_seps)} column separators at x: {column_seps}")
    
    # Step 2: Detect row separators
    print("\n2. Detecting row separators...")
    row_seps = detect_row_separators(gray)
    print(f"   Found {len(row_seps)} row separators")
    print(f"   First 10 row positions: {row_seps[:10]}")
    
    # Step 3: Create grid of cells
    print("\n3. Creating table grid...")
    cells = create_table_grid(gray, column_seps, row_seps)
    print(f"   Created grid with {len(cells)} cells")
    
    # Step 4: OCR each cell
    print("\n4. OCR-ing each cell...")
    all_text = []
    gex_count = 0
    bl_count = 0
    number_count = 0
    
    for idx, cell in enumerate(cells):
        cell_results = ocr_cell(gray, cell, psm=7)
        for result in cell_results:
            text = result['text']
            all_text.append(text)
            
            # Count specific patterns
            if 'GEX' in text.upper():
                gex_count += 1
            if 'BL' in text.upper() or 'BLIND' in text.upper():
                bl_count += 1
            if any(c.isdigit() for c in text):
                number_count += 1
    
    print(f"   Processed {len(cells)} cells")
    print(f"   Total text elements extracted: {len(all_text)}")
    
    # Step 5: Analysis
    print("\n5. RESULTS:")
    print("=" * 80)
    print(f"Total text elements detected: {len(all_text)}")
    print(f"Numbers detected: {number_count}")
    print(f"GEX mentions: {gex_count}")
    print(f"BL/Blind Spot mentions: {bl_count}")
    
    # Show sample
    print(f"\nSample detected text (first 30):")
    for i, text in enumerate(all_text[:30]):
        print(f"  {i+1}. '{text}'")
    
    print("\n" + "=" * 80)
    print("COMPARISON:")
    print(f"Baseline (whole image OCR): ~30 text elements, 0 GEX")
    print(f"Table sectioning approach: {len(all_text)} text elements, {gex_count} GEX")
    print("=" * 80)
    
    return all_text, gex_count, bl_count

if __name__ == "__main__":
    # Test with your image
    img_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\test_images\2025-10-03_125021.png"
    
    results, gex, bl = test_table_sectioning(img_path)
    
    print(f"\n✅ Test complete!")
    print(f"   If GEX > 0, table sectioning WORKS!")
    print(f"   Next: Integrate this approach into image_service.py")
