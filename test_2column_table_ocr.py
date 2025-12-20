"""
Optimized OCR for simple 2-column tables (Blind Spots and Gamma Levels)
Each image: Header + 10-13 data rows + 2 columns (Level Name | Value)
"""
import cv2
import numpy as np
import pytesseract
from PIL import Image

def detect_2_columns(image_gray):
    """
    Detect the dividing line between 2 columns
    Returns x-coordinate of column separator
    """
    height, width = image_gray.shape
    
    # Calculate vertical projection (sum of dark pixels per column)
    vertical_projection = np.sum(image_gray < 200, axis=0)
    
    # Find the minimum point (the gap between columns)
    # Usually around the middle of the image
    mid_start = width // 3
    mid_end = 2 * width // 3
    
    mid_section = vertical_projection[mid_start:mid_end]
    min_pos = np.argmin(mid_section) + mid_start
    
    return min_pos

def detect_rows(image_gray, skip_header=True):
    """
    Detect all rows in the table
    If automatic detection fails, divide into equal sections
    Returns list of (y_start, y_end) tuples for each row
    """
    height, width = image_gray.shape
    
    # Calculate horizontal projection
    horizontal_projection = np.sum(image_gray < 200, axis=1)
    
    # Smooth to reduce noise
    kernel_size = 5
    smoothed = np.convolve(horizontal_projection, np.ones(kernel_size)/kernel_size, mode='same')
    
    # Method 1: Try to find row separators
    mean_proj = np.mean(smoothed)
    threshold = mean_proj * 0.2  # Lower threshold to be more sensitive
    
    rows = []
    in_row = False
    row_start = 0
    
    for y in range(height):
        if smoothed[y] > threshold and not in_row:
            row_start = y
            in_row = True
        elif smoothed[y] <= threshold and in_row:
            if y - row_start > 10:
                rows.append((row_start, y))
            in_row = False
    
    if in_row and height - row_start > 10:
        rows.append((row_start, height))
    
    # Method 2: If we found very few rows, divide evenly
    if len(rows) < 5:
        print("   Auto-detection found few rows, using even division...")
        # Assume 11-14 rows total (1 header + 10-13 data)
        # Try dividing into 11 equal sections first
        rows = []
        num_rows = 11  # Assume blind spots (can adjust)
        row_height = height // num_rows
        
        for i in range(num_rows):
            y_start = i * row_height
            y_end = (i + 1) * row_height
            rows.append((y_start, y_end))
    
    # Skip header row if requested
    if skip_header and len(rows) > 0:
        rows = rows[1:]
    
    return rows

def ocr_cell(image_gray, x_start, x_end, y_start, y_end):
    """
    OCR a single cell with aggressive preprocessing
    """
    # Extract cell
    cell = image_gray[y_start:y_end, x_start:x_end]
    
    # Add padding to avoid edge issues
    cell = cv2.copyMakeBorder(cell, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=255)
    
    # Scale up 4x for better recognition
    scale = 4
    cell = cv2.resize(cell, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    
    # Apply binary threshold
    cell = cv2.threshold(cell, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    
    # Slight dilation to thicken text
    kernel = np.ones((2,2), np.uint8)
    cell = cv2.dilate(cell, kernel, iterations=1)
    
    # OCR with PSM 7 (single text line)
    config = '--oem 3 --psm 7'
    text = pytesseract.image_to_string(cell, config=config).strip()
    
    return text

def process_2column_table(image_path):
    """
    Main function to process a 2-column table image
    """
    print("=" * 80)
    print("PROCESSING 2-COLUMN TABLE")
    print("=" * 80)
    print(f"\nImage: {image_path}\n")
    
    # Load image
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape
    
    print(f"Image size: {width} x {height}")
    
    # CRITICAL: Check if image has dark background (white text on dark)
    # If mean pixel value < 128, it's a dark background - INVERT IT
    mean_val = np.mean(gray)
    print(f"   Mean pixel value: {mean_val:.0f}")
    
    if mean_val < 128:
        print(f"   🔄 Dark background detected - inverting image (white text → black text)")
        gray = cv2.bitwise_not(gray)  # Invert: white becomes black, black becomes white
    else:
        print(f"   ✅ Light background - no inversion needed")
    
    # Step 1: Detect column separator
    print("\n1. Detecting columns...")
    col_separator = detect_2_columns(gray)
    print(f"   Column separator at x={col_separator}")
    print(f"   Column 1 (Level names): x=0-{col_separator}")
    print(f"   Column 2 (Values): x={col_separator}-{width}")
    
    # Step 2: Detect rows
    print("\n2. Detecting rows (skipping header)...")
    rows = detect_rows(gray, skip_header=True)
    print(f"   Found {len(rows)} data rows")
    
    # Step 3: OCR each cell
    print("\n3. Extracting level data...")
    levels = []
    
    for i, (y_start, y_end) in enumerate(rows):
        # OCR left column (level name)
        level_name = ocr_cell(gray, 0, col_separator, y_start, y_end)
        
        # OCR right column (value)
        value_text = ocr_cell(gray, col_separator, width, y_start, y_end)
        
        # Clean up
        level_name = level_name.strip()
        value_text = value_text.strip()
        
        if level_name and value_text:
            levels.append({
                'name': level_name,
                'value': value_text,
                'row': i + 1
            })
            print(f"   Row {i+1}: '{level_name}' = '{value_text}'")
    
    # Step 4: Analysis
    print("\n" + "=" * 80)
    print("RESULTS:")
    print("=" * 80)
    print(f"Total levels extracted: {len(levels)}")
    
    # Count patterns
    gex_count = sum(1 for l in levels if 'GEX' in l['name'].upper())
    bl_count = sum(1 for l in levels if 'BL' in l['name'].upper())
    gamma_wall = sum(1 for l in levels if 'GAMMA' in l['name'].upper() and 'WALL' in l['name'].upper())
    max_min = sum(1 for l in levels if 'MAX' in l['name'].upper() or 'MIN' in l['name'].upper())
    
    print(f"\nLevel name breakdown:")
    print(f"  GEX labels: {gex_count} (expect 4 for gamma, 0 for blind spots)")
    print(f"  BL labels: {bl_count} (expect 10 for blind spots, 0 for gamma)")
    print(f"  Gamma Wall: {gamma_wall}")
    print(f"  Max/Min: {max_min}")
    
    # Determine if this is blind spots or gamma
    if bl_count > 5:
        print(f"\n✅ Detected as BLIND SPOTS image (found {bl_count} BL labels)")
        expected = 10
    else:
        print(f"\n✅ Detected as GAMMA LEVELS image (found {gex_count} GEX labels)")
        expected = 13
    
    print(f"Expected rows: {expected}")
    print(f"Extracted rows: {len(levels)}")
    
    if len(levels) >= expected:
        print(f"✅ SUCCESS! Extracted all expected levels")
    else:
        print(f"⚠️ Missing {expected - len(levels)} levels")
    
    print("=" * 80)
    
    return levels

if __name__ == "__main__":
    # Test with your actual image from IMAGES folder
    img_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\IMAGES\2025-04-28_130149.png"
    
    levels = process_2column_table(img_path)
    
    print(f"\n📊 NEXT STEPS:")
    print(f"   1. Test with your actual blind spots image")
    print(f"   2. Test with your actual gamma levels image")
    print(f"   3. If both work well, integrate into image_service.py")
    print(f"   4. Should achieve 100% detection (115/115 levels)")
