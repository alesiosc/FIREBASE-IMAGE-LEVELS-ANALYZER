"""
Detect 5 ticker sections stacked vertically in the image
Each section contains 2 tables (blind spots + gamma levels)
"""
import cv2
import numpy as np
import pytesseract

def detect_ticker_sections(image_gray):
    """
    Detect horizontal separators between 5 ticker sections
    Returns list of y-coordinates dividing the image into sections
    """
    height, width = image_gray.shape
    
    # Calculate horizontal projection (sum of dark pixels in each row)
    horizontal_projection = np.sum(image_gray < 200, axis=1)
    
    # Smooth the projection to reduce noise
    kernel_size = 10
    smoothed = np.convolve(horizontal_projection, np.ones(kernel_size)/kernel_size, mode='same')
    
    # Find large gaps (white space between ticker sections)
    # These should be significantly lower than text-heavy areas
    mean_projection = np.mean(smoothed)
    
    # A separator has very few dark pixels (mostly white space)
    separator_threshold = mean_projection * 0.2
    
    # Find continuous regions of low projection (white space)
    in_separator = False
    separator_regions = []
    start_y = 0
    
    for y in range(height):
        if smoothed[y] < separator_threshold and not in_separator:
            start_y = y
            in_separator = True
        elif smoothed[y] >= separator_threshold and in_separator:
            # End of separator - must be at least 15 pixels tall
            if (y - start_y) >= 15:
                separator_center = (start_y + y) // 2
                separator_regions.append((start_y, y, separator_center))
            in_separator = False
    
    # We need exactly 4 separators to create 5 sections
    # Take the 4 largest gaps
    separator_regions.sort(key=lambda x: x[1] - x[0], reverse=True)
    separators = [sep[2] for sep in separator_regions[:4]]
    separators.sort()  # Sort by position top to bottom
    
    return separators

def extract_ticker_sections(image_gray, separators):
    """
    Split image into 5 ticker sections based on separators
    Returns list of (y_start, y_end, section_image) tuples
    """
    height, width = image_gray.shape
    
    # Add image boundaries
    boundaries = [0] + separators + [height]
    
    sections = []
    for i in range(len(boundaries) - 1):
        y_start = boundaries[i]
        y_end = boundaries[i + 1]
        section_img = image_gray[y_start:y_end, :]
        sections.append((y_start, y_end, section_img))
    
    return sections

def ocr_section_with_scaling(section_img, psm=6):
    """
    OCR a ticker section with aggressive preprocessing
    """
    # Scale up 3x for better text recognition
    scale_factor = 3
    scaled = cv2.resize(section_img, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_CUBIC)
    
    # Apply binary threshold
    thresh = cv2.threshold(scaled, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    
    # Slight dilation to thicken text
    kernel = np.ones((2,2), np.uint8)
    dilated = cv2.dilate(thresh, kernel, iterations=1)
    
    # OCR with PSM 6 (uniform block of text)
    config = f'--oem 3 --psm {psm}'
    data = pytesseract.image_to_data(dilated, config=config, output_type=pytesseract.Output.DICT)
    
    # Extract text with positions
    results = []
    for i, text in enumerate(data['text']):
        conf = data['conf'][i]
        if conf > 30 and text.strip():
            results.append({
                'text': text.strip(),
                'conf': conf,
                'x': data['left'][i] // scale_factor,
                'y': data['top'][i] // scale_factor
            })
    
    return results

def test_ticker_section_detection(image_path):
    """
    Main test function
    """
    print("=" * 80)
    print("TESTING TICKER SECTION DETECTION (5 sections stacked vertically)")
    print("=" * 80)
    print(f"\nImage: {image_path}\n")
    
    # Load image
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape
    
    print(f"Image size: {width} x {height}")
    
    # Step 1: Detect ticker sections
    print("\n1. Detecting ticker sections (horizontal separators)...")
    separators = detect_ticker_sections(gray)
    print(f"   Found {len(separators)} separators at y positions: {separators}")
    print(f"   This creates {len(separators) + 1} sections")
    
    # Step 2: Extract sections
    print("\n2. Extracting ticker sections...")
    sections = extract_ticker_sections(gray, separators)
    print(f"   Extracted {len(sections)} sections")
    
    for i, (y_start, y_end, section_img) in enumerate(sections):
        section_height = y_end - y_start
        print(f"   Section {i+1}: y={y_start}-{y_end} (height={section_height}px)")
    
    # Step 3: OCR each section
    print("\n3. OCR-ing each ticker section...")
    all_detections = []
    section_stats = []
    
    for i, (y_start, y_end, section_img) in enumerate(sections):
        print(f"\n   Section {i+1}:")
        results = ocr_section_with_scaling(section_img, psm=6)
        
        # Count patterns
        gex_count = sum(1 for r in results if 'GEX' in r['text'].upper())
        bl_count = sum(1 for r in results if 'BL' in r['text'].upper() or 'BLIND' in r['text'].upper())
        number_count = sum(1 for r in results if any(c.isdigit() for c in r['text']))
        
        print(f"      Total text: {len(results)}")
        print(f"      GEX mentions: {gex_count}")
        print(f"      BL mentions: {bl_count}")
        print(f"      Numbers: {number_count}")
        
        # Show sample
        sample = [r['text'] for r in results[:10]]
        print(f"      Sample: {sample}")
        
        all_detections.extend(results)
        section_stats.append({
            'section': i+1,
            'total': len(results),
            'gex': gex_count,
            'bl': bl_count,
            'numbers': number_count
        })
    
    # Step 4: Summary
    print("\n" + "=" * 80)
    print("RESULTS SUMMARY:")
    print("=" * 80)
    
    total_text = len(all_detections)
    total_gex = sum(s['gex'] for s in section_stats)
    total_bl = sum(s['bl'] for s in section_stats)
    
    print(f"Total sections: {len(sections)}")
    print(f"Total text elements: {total_text}")
    print(f"Total GEX mentions: {total_gex}")
    print(f"Total BL mentions: {total_bl}")
    
    print(f"\nPer-section breakdown:")
    for stat in section_stats:
        print(f"  Section {stat['section']}: {stat['total']} text, {stat['gex']} GEX, {stat['bl']} BL")
    
    print("\n" + "=" * 80)
    print("COMPARISON:")
    print(f"Baseline (whole image): 91 levels detected, 0 GEX")
    print(f"Section-by-section: {total_text} text elements, {total_gex} GEX mentions")
    print("=" * 80)
    
    expected_sections = 5
    expected_per_section = 23
    expected_total = 115
    
    if len(sections) == expected_sections:
        print(f"\n✅ Detected correct number of sections ({expected_sections})")
    else:
        print(f"\n⚠️ Expected {expected_sections} sections, got {len(sections)}")
    
    if total_gex > 0:
        print(f"✅ SUCCESS! Detected {total_gex} GEX labels (was 0 before)")
    else:
        print(f"❌ Still not detecting GEX labels")
    
    print(f"\nExpected: {expected_total} levels total ({expected_per_section} per section)")
    print(f"Detected: ~{total_text} text elements")
    
    return sections, all_detections

if __name__ == "__main__":
    # Test with actual image path
    # NOTE: Update this path to your actual 5-ticker image
    img_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\test_images\2025-10-03_125021.png"
    
    sections, detections = test_ticker_section_detection(img_path)
    
    print(f"\n📊 Next step: If this shows 5 sections and detects GEX labels,")
    print(f"   integrate this approach into image_service.py")
