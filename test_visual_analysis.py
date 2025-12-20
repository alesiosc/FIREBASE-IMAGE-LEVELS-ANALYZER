"""
Visual analysis of the image to understand its structure
"""
import cv2
import numpy as np

def analyze_image_structure(image_path):
    """
    Analyze the image to understand table structure
    """
    print("=" * 80)
    print("IMAGE STRUCTURE ANALYSIS")
    print("=" * 80)
    
    # Load image
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    height, width = gray.shape
    print(f"\n1. Image dimensions: {width} x {height}")
    
    # Analyze vertical projection (to find columns)
    print("\n2. VERTICAL PROJECTION ANALYSIS (Finding Columns):")
    vertical_projection = np.sum(gray < 200, axis=0)  # Count dark pixels
    
    # Find peaks (areas with text) and valleys (white space)
    mean_projection = np.mean(vertical_projection)
    print(f"   Mean vertical projection: {mean_projection:.0f}")
    print(f"   Max vertical projection: {np.max(vertical_projection):.0f}")
    print(f"   Min vertical projection: {np.min(vertical_projection):.0f}")
    
    # Find columns by looking for valleys (low projection values)
    valley_threshold = mean_projection * 0.3
    valleys = []
    for x in range(1, width-1):
        if vertical_projection[x] < valley_threshold:
            # Check if it's a local minimum
            if vertical_projection[x] < vertical_projection[x-1] and vertical_projection[x] < vertical_projection[x+1]:
                valleys.append(x)
    
    # Group nearby valleys
    column_separators = []
    if valleys:
        current_group = [valleys[0]]
        for v in valleys[1:]:
            if v - current_group[-1] < 10:  # Within 10 pixels
                current_group.append(v)
            else:
                # End of group
                column_separators.append(int(np.mean(current_group)))
                current_group = [v]
        if current_group:
            column_separators.append(int(np.mean(current_group)))
    
    print(f"   Detected {len(column_separators)} potential column separators:")
    print(f"   Positions: {column_separators}")
    
    # Analyze horizontal projection (to find rows)
    print("\n3. HORIZONTAL PROJECTION ANALYSIS (Finding Rows):")
    horizontal_projection = np.sum(gray < 200, axis=1)  # Count dark pixels
    
    mean_h_projection = np.mean(horizontal_projection)
    print(f"   Mean horizontal projection: {mean_h_projection:.0f}")
    print(f"   Max horizontal projection: {np.max(horizontal_projection):.0f}")
    print(f"   Min horizontal projection: {np.min(horizontal_projection):.0f}")
    
    # Find rows by looking for valleys
    valley_h_threshold = mean_h_projection * 0.3
    row_valleys = []
    for y in range(1, height-1):
        if horizontal_projection[y] < valley_h_threshold:
            if horizontal_projection[y] < horizontal_projection[y-1] and horizontal_projection[y] < horizontal_projection[y+1]:
                row_valleys.append(y)
    
    # Group nearby row valleys
    row_separators = []
    if row_valleys:
        current_group = [row_valleys[0]]
        for v in row_valleys[1:]:
            if v - current_group[-1] < 5:  # Within 5 pixels
                current_group.append(v)
            else:
                row_separators.append(int(np.mean(current_group)))
                current_group = [v]
        if current_group:
            row_separators.append(int(np.mean(current_group)))
    
    print(f"   Detected {len(row_separators)} potential row separators")
    if len(row_separators) <= 20:
        print(f"   Positions: {row_separators}")
    else:
        print(f"   First 20 positions: {row_separators[:20]}")
    
    # Save visualization
    print("\n4. Creating visualization...")
    vis_img = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    
    # Draw column separators in red
    for x in column_separators:
        cv2.line(vis_img, (x, 0), (x, height), (0, 0, 255), 2)
    
    # Draw row separators in blue
    for y in row_separators:
        cv2.line(vis_img, (0, y), (width, y), (255, 0, 0), 1)
    
    output_path = "D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\table_grid_visualization.png"
    cv2.imwrite(output_path, vis_img)
    print(f"   Saved visualization to: {output_path}")
    print(f"   Red lines = column separators")
    print(f"   Blue lines = row separators")
    
    # Estimate cells
    num_columns = len(column_separators) + 1
    num_rows = len(row_separators) + 1
    total_cells = num_columns * num_rows
    
    print(f"\n5. ESTIMATED TABLE STRUCTURE:")
    print(f"   Columns: {num_columns}")
    print(f"   Rows: {num_rows}")
    print(f"   Total cells: {total_cells}")
    
    print("\n" + "=" * 80)
    print("RECOMMENDATION:")
    if len(column_separators) < 3:
        print("   ⚠️ Very few columns detected - image might not have clear column structure")
        print("   Try: Different approach or manual region definition")
    elif len(row_separators) < 10:
        print("   ⚠️ Very few rows detected - adjust row detection threshold")
    else:
        print("   ✅ Good structure detected - proceed with cell-by-cell OCR")
    print("=" * 80)
    
    return column_separators, row_separators

if __name__ == "__main__":
    img_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\test_images\2025-10-03_125021.png"
    
    cols, rows = analyze_image_structure(img_path)
    
    print(f"\n📊 OPEN THE VISUALIZATION IMAGE TO SEE DETECTED GRID")
    print(f"   Location: D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\table_grid_visualization.png")
