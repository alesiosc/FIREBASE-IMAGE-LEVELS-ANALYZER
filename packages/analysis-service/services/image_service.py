import cv2
import numpy as np
import io
from PIL import Image
import re
import pytesseract
import logging
import pandas as pd
import os

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# If you're on Windows, you might need to set the path to the Tesseract executable
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# ==============================================================================
# CONFIGURABLE VALIDATION SETTINGS
# ==============================================================================
# Adjust these values if market prices move outside current ranges
# or if you need to fine-tune OCR garbage detection.
# ==============================================================================

# Valid value ranges for each ticker type
# Values outside these ranges are rejected as OCR garbage
# Format: 'TICKER': (min_value, max_value)
VALID_RANGES = {
    'NQ': (15000, 35000),   # NQ futures: 5-digit values (adjust if NQ moves outside this)
    'ES': (4000, 10000),    # ES futures: 4-digit values (adjust if ES moves outside this)
    'YM': (30000, 70000),   # YM futures: 5-digit values (adjust if YM moves outside this)
}

# Majority voting threshold for detecting image ticker type
# If this percentage of values fall into one ticker's range,
# treat the entire image as that ticker and reject outliers.
# Set to 1.0 to disable majority voting (100% threshold = never triggered)
MAJORITY_THRESHOLD = 0.80  # 80% - increase if too many values are being filtered


def detect_ticker_from_filename(filename):
    """Detect ticker type from filename."""
    if not filename:
        return None
    filename_lower = filename.lower()
    if 'nq' in filename_lower:
        return 'NQ'
    elif 'es' in filename_lower:
        return 'ES'
    elif 'ym' in filename_lower:
        return 'YM'
    return None


def detect_ticker_from_value(value):
    """Detect likely ticker from value's digit count and range."""
    try:
        val = float(value)
        int_val = int(val)
        digits = len(str(int_val))
        
        # 4-digit values are ES (4000-10000)
        if digits == 4 and 4000 <= val <= 10000:
            return 'ES'
        # 5-digit values: check if NQ or YM range
        elif digits == 5:
            if 15000 <= val <= 35000:
                return 'NQ'
            elif 30000 <= val <= 70000:
                return 'YM'
        return None
    except (ValueError, TypeError):
        return None


def is_valid_value(value, source_image=None):
    """
    Check if a value is within valid range for its ticker type.
    Ticker is detected from filename or inferred from value.
    
    STRICT VALIDATION:
    - If ticker is detected from filename, use that ticker's range
    - If no ticker in filename, value must match one of the known ticker ranges
    - Values that don't match ANY known range are REJECTED (no loose fallback)
    """
    try:
        val = float(value)
        
        # Try to detect ticker from filename first
        ticker = detect_ticker_from_filename(source_image)
        
        if ticker:
            # Filename specifies ticker - use that range strictly
            min_val, max_val = VALID_RANGES[ticker]
            return min_val <= val <= max_val
        else:
            # No ticker in filename - value must match one of the known ranges
            # This rejects garbage values that don't fit any ticker
            for ticker_name, (min_val, max_val) in VALID_RANGES.items():
                if min_val <= val <= max_val:
                    return True
            # Value doesn't match ANY valid ticker range - reject it
            return False
    except (ValueError, TypeError):
        return False


def detect_majority_ticker(levels):
    """
    Detect the dominant ticker type based on majority of values.
    
    If 80%+ of values fall into one ticker's range, that becomes the 
    "detected ticker" for the entire batch, and outliers are flagged.
    
    Returns: (ticker_name, filtered_levels) or (None, levels) if no majority
    """
    if not levels:
        return None, levels
    
    # Count values in each ticker range
    ticker_counts = {'NQ': 0, 'ES': 0, 'YM': 0, 'UNKNOWN': 0}
    
    for level in levels:
        val = level.get('value', 0)
        ticker = detect_ticker_from_value(val)
        if ticker:
            ticker_counts[ticker] += 1
        else:
            ticker_counts['UNKNOWN'] += 1
    
    total = len(levels)
    
    # Check if any ticker has majority
    for ticker, count in ticker_counts.items():
        if ticker != 'UNKNOWN' and count / total >= MAJORITY_THRESHOLD:
            # Found majority ticker - filter out values outside its range
            min_val, max_val = VALID_RANGES[ticker]
            filtered_levels = []
            
            for level in levels:
                val = level.get('value', 0)
                if min_val <= val <= max_val:
                    filtered_levels.append(level)
                else:
                    logger.warning(f"MAJORITY FILTER: Rejected {val} - not in {ticker} range ({min_val}-{max_val})")
            
            logger.info(f"MAJORITY VOTING: Detected {ticker} ({count}/{total} = {count/total*100:.1f}%). Filtered {len(levels) - len(filtered_levels)} outliers.")
            return ticker, filtered_levels
    
    # No majority found - return all levels unchanged
    logger.debug(f"MAJORITY VOTING: No clear majority. Counts: {ticker_counts}")
    return None, levels


def extract_levels_from_image(image_bytes: bytes, source_image: str = None):
    """
    Extracts trading level data from an image using OCR.

    This function processes a trading chart image to identify and extract price levels.
    It uses pytesseract for OCR to detect price values.

    Args:
        image_bytes: The bytes of the image file.
        source_image: The source image filename (optional)

    Returns:
        A list of dictionaries, where each dictionary represents a level.
        Returns an empty list if no levels are found.
    """
    logger.info("INFO:     Starting extract_levels_from_image function...")
    logger.debug(f"Image bytes length: {len(image_bytes)}")

    try:
        result = extract_levels_with_ocr(image_bytes, source_image)
        logger.info(f"INFO:     Successfully extracted {len(result)} levels from image")
        
        # Apply majority voting to filter outliers
        # If 80%+ of values are in one ticker's range, filter out the rest
        majority_ticker, filtered_result = detect_majority_ticker(result)
        if majority_ticker and len(filtered_result) != len(result):
            logger.info(f"INFO:     Majority voting filtered: {len(result)} -> {len(filtered_result)} levels (detected {majority_ticker})")
            return filtered_result
        
        return result
    except Exception as e:
        logger.error(f"ERROR:    Failed to extract levels from image: {e}")
        return []


def detect_2_columns(image_gray):
    """Detect the dividing line between 2 columns"""
    height, width = image_gray.shape
    vertical_projection = np.sum(image_gray < 200, axis=0)
    mid_start = width // 3
    mid_end = 2 * width // 3
    mid_section = vertical_projection[mid_start:mid_end]
    min_pos = np.argmin(mid_section) + mid_start
    return min_pos

def detect_rows(image_gray, skip_header=True):
    """Detect all rows in the table"""
    height, width = image_gray.shape
    horizontal_projection = np.sum(image_gray < 200, axis=1)
    kernel_size = 5
    smoothed = np.convolve(horizontal_projection, np.ones(kernel_size)/kernel_size, mode='same')

    mean_proj = np.mean(smoothed)
    threshold = mean_proj * 0.2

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

    # If few rows found, divide evenly
    if len(rows) < 5:
        logger.info("INFO:     Using even row division...")
        rows = []
        num_rows = 11
        row_height = height // num_rows
        for i in range(num_rows):
            rows.append((i * row_height, (i + 1) * row_height))

    if skip_header and len(rows) > 0:
        rows = rows[1:]

    return rows

def ocr_cell(image_gray, x_start, x_end, y_start, y_end):
    """OCR a single cell with aggressive preprocessing"""
    cell = image_gray[y_start:y_end, x_start:x_end]
    cell = cv2.copyMakeBorder(cell, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=255)

    scale = 4
    cell = cv2.resize(cell, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    cell = cv2.threshold(cell, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    kernel = np.ones((2,2), np.uint8)
    cell = cv2.dilate(cell, kernel, iterations=1)

    config = '--oem 3 --psm 7'
    text = pytesseract.image_to_string(cell, config=config).strip()
    return text

def extract_levels_with_ocr(image_bytes: bytes, source_image: str = None):
    """
    Alternative implementation using OCR to extract actual text from images.
    Would require pytesseract installation.
    """
    logger.info("INFO:     Starting OCR extraction...")
    logger.debug(f"Image bytes length: {len(image_bytes)}")

    try:
        # Convert bytes to an OpenCV image
        logger.debug("DEBUG:    Converting bytes to OpenCV image...")
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # Preprocess the image for better OCR results
        logger.debug("DEBUG:    Preprocessing image (grayscale)...")
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # CRITICAL: Check if image has dark background (white text on dark)
        mean_val = np.mean(gray)
        logger.info(f"INFO:     Mean pixel value: {mean_val:.0f}")

        # If mean < 128, image is DARK (black/purple background with white text)
        # Dark backgrounds need inversion to make text black on white for Tesseract
        if mean_val < 128:
            logger.info("INFO:     🔄 Dark background detected (mean < 128) - inverting image")
            gray = cv2.bitwise_not(gray)  # Invert: white text → black text
        else:
            logger.info("INFO:     ✅ Light background (mean >= 128) - no inversion needed")

        # SCALE UP IMAGE 2X for better text recognition (reduced from 4x for speed)
        logger.info("INFO:     Scaling up image 2x for better text detection...")
        scale_factor = 2
        width = int(gray.shape[1] * scale_factor)
        height = int(gray.shape[0] * scale_factor)
        gray = cv2.resize(gray, (width, height), interpolation=cv2.INTER_CUBIC)

        # Apply binary threshold with Otsu's method for automatic threshold detection
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)

        # Apply dilation to thicken text
        kernel = np.ones((2,2), np.uint8)
        thresh = cv2.dilate(thresh, kernel, iterations=1)

        # Use cell-by-cell OCR approach (the one that got 100% detection!)
        logger.info("INFO:     ========================================")
        logger.info("INFO:     USING CELL-BY-CELL OCR APPROACH")
        logger.info("INFO:     ========================================")

        # First, do a full OCR pass to detect ticker sections
        # IMPORTANT: Use grayscale image (gray) NOT thresholded image (thresh)
        # because the purple header containing (SPY) gets destroyed by thresholding
        logger.info("INFO:     Running full OCR on GRAYSCALE image to detect ticker sections...")
        ocr_data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DATAFRAME)

        # Extract ticker sections from the OCR data
        tickers = extract_ticker_from_ocr(ocr_data)
        logger.info(f"INFO:     Found {len(tickers)} ticker sections: {tickers}")

        # Step 1: Detect 2 columns
        col_separator = detect_2_columns(thresh)
        logger.info(f"INFO:     Column separator at x={col_separator}")

        # Step 2: Detect rows
        rows = detect_rows(thresh, skip_header=True)
        logger.info(f"INFO:     Found {len(rows)} data rows")

        # Step 3: OCR each cell
        levels = []
        height, width = thresh.shape

        for i, (y_start, y_end) in enumerate(rows):
            # OCR left column (level name)
            level_name = ocr_cell(thresh, 0, col_separator, y_start, y_end)
            logger.debug(f"DEBUG:    Row {i+1} name: '{level_name}'")

            # OCR right column (value)
            value_text = ocr_cell(thresh, col_separator, width, y_start, y_end)
            logger.debug(f"DEBUG:    Row {i+1} value: '{value_text}'")

            if not level_name:
                logger.warning(f"WARNING:  Row {i+1}: Empty level name, skipping")
            if not value_text:
                logger.warning(f"WARNING:  Row {i+1}: Empty value, skipping")

            if level_name and value_text:
                try:
                    import re
                    # First, try to fix common OCR artifacts where digits are misread as slashes
                    # Convert patterns like "6/61" to "6761", "6/16" to "6716", etc. where we know these should be 4-digit ES values
                    fixed_value_text = value_text

                    # Look for number patterns with slash artifacts (like "6/61.02" or "6/16.73")
                    slash_pattern = re.search(r'(\d+)/(\d+\.?\d*)', value_text)
                    if slash_pattern:
                        # Extract the parts: e.g. "6/61.02" -> "6" and "61.02"
                        first_part = slash_pattern.group(1)
                        second_part = slash_pattern.group(2)

                        # For ES levels that should be 4 digits, try to reconstruct the original number
                        # Common OCR error patterns we want to fix: "6/61" -> "6761", "6/16" -> "6716", etc.
                        if len(first_part) == 1 and len(second_part) >= 2:
                            # This looks like an OCR error where a middle digit was read as "/"
                            # Try to form a 4-digit number: likely the original was first_part + [some_digit] + second_part
                            # Based on your example, the missing digits are likely 7s: "6761", "6716"
                            reconstructed = first_part + '7' + second_part
                            value_str = reconstructed
                        elif len(first_part) == 2 and len(second_part) >= 2:
                            # Handle patterns like "65/1.02" -> "6561.02" where middle digit is read as "/"
                            reconstructed = first_part + first_part[-1] + second_part  # "65" + "5" + "1.02" -> "6551.02" - This is wrong
                            # Better approach: Try to determine what digit was misread as "/"
                            # Most common middle digits misread as "/" are 6 and 7
                            # Try both possibilities and see which one makes more sense (4-5 digits total for ES/NQ)
                            reconstructed_6 = first_part + '6' + second_part
                            reconstructed_7 = first_part + '7' + second_part

                            # Choose the one that results in a more typical ES/NQ price range
                            try:
                                val_6 = float(reconstructed_6)
                                val_7 = float(reconstructed_7)
                                # ES prices are typically 4000-5000+, NQ prices are typically 15000-20000+
                                # For 2-digit first part like "65", we're likely looking for a 4-5 digit number
                                if 4000 <= val_6 <= 25000:  # ES or similar range
                                    value_str = reconstructed_6
                                elif 4000 <= val_7 <= 25000:  # ES or similar range
                                    value_str = reconstructed_7
                                else:
                                    # If neither fits typical ranges, default to pattern with 7
                                    value_str = reconstructed_7
                            except ValueError:
                                # If conversion fails, default to 7 pattern
                                value_str = reconstructed_7
                        else:
                            # Standard number extraction for other cases
                            number_match = re.search(r'(\d+\.?\d*)', value_text)
                            value_str = number_match.group(1) if number_match else value_text
                    else:
                        # Standard number extraction for cases without slash artifacts
                        number_match = re.search(r'(\d+\.?\d*)', value_text)
                        if number_match:
                            value_str = number_match.group(1)
                        else:
                            # If no number pattern found, use comprehensive character removal
                            value_str = value_text.replace('~', '').replace('—', '').replace('–', '').replace('§', '').replace('©', '').replace('®', '').replace('/', '').replace('|', '').replace('E', '').replace(' ', '').replace('=', '').replace('o', '').replace('l', '').replace('S', '').replace('B', '').replace('D', '').replace('Z', '').replace('O', '').replace('I', '').replace('A', '').replace('G', '').replace('T', '').replace('e', '').replace(',', '').replace(';', '').replace(':', '').replace('\\', '').replace('"', '').replace("'", '').replace('(', '').replace(')', '').replace('[', '').replace(']', '').replace('*', '').replace('+', '').replace('-', '').replace('_', '').replace('#', '').replace('@', '').replace('!', '').replace('%', '').replace('&', '')

                    value_str = value_str.strip()
                    
                    # FIX: Detect and remove leading duplicate digits (OCR artifact)
                    # OCR sometimes reads "6886.73" as "66886.73" adding an extra leading digit
                    # Pattern: If first two digits are the same AND the result would be 5+ digits,
                    # AND removing the first digit would give us a 4-digit ES range value, remove it
                    if len(value_str) >= 5:
                        # Get just the integer part (before decimal)
                        int_part = value_str.split('.')[0]
                        if len(int_part) >= 5 and int_part[0] == int_part[1]:
                            # Check if removing first digit gives us a valid 4-digit ES range value
                            potential_fixed = value_str[1:]  # Remove first character
                            try:
                                fixed_val = float(potential_fixed.split('.')[0])
                                # ES values are typically 4000-7500, NQ values are 14000-22000
                                # If the "fixed" value is in ES range, use it
                                if 4000 <= fixed_val <= 7500:
                                    logger.info(f"INFO:     Fixed duplicate leading digit OCR artifact: '{value_str}' -> '{potential_fixed}'")
                                    value_str = potential_fixed
                            except ValueError:
                                pass  # Keep original if conversion fails
                    
                    value = float(value_str)

                    # Fix partial level names and OCR errors (handles ODTE truncation, BL digit mapping, etc.)
                    level_name = fix_partial_level_names(level_name)

                    # Determine ticker for this level
                    # Calculate the vertical center of this row
                    row_center_y = (y_start + y_end) // 2

                    # Find which ticker section this row belongs to
                    level_ticker = None

                    if tickers and len(tickers) > 0:
                        # Log all tickers for debugging
                        logger.info(f"INFO:     === Row {i+1} TICKER ASSIGNMENT DEBUG ===")
                        logger.info(f"INFO:     Row y_start={y_start}, y_end={y_end}, center_y={row_center_y}")
                        logger.info(f"INFO:     Available tickers: {tickers}")
                        
                        # Check if this level is BEFORE the first bracketed ticker
                        first_ticker_y = tickers[0][1]
                        print(f"=== ROW {i+1} TICKER ASSIGNMENT ===")
                        print(f"  row_center_y={row_center_y}, first_ticker_y={first_ticker_y}")
                        print(f"  tickers list: {tickers}")
                        if row_center_y < first_ticker_y:
                            # This level is above all bracketed tickers - use digit count fallback
                            level_ticker = determine_ticker_by_format(value_str, source_image)
                            print(f"  BEFORE first ticker - using fallback: {level_ticker}")
                            logger.info(f"INFO:     Row {i+1} at y={row_center_y} is BEFORE first ticker at y={first_ticker_y}. Using fallback: {level_ticker}")
                        else:
                            # Find the ticker section this level belongs to
                            print(f"  Searching for matching ticker...")
                            for j in range(len(tickers)):
                                ticker_name, ticker_y = tickers[j]
                                print(f"    j={j}: ticker='{ticker_name}' at y={ticker_y}")
                                # Check if this level is below this ticker
                                if row_center_y >= ticker_y:
                                    # Check if there's a next ticker
                                    if j + 1 < len(tickers):
                                        next_ticker_y = tickers[j + 1][1]
                                        print(f"    Next ticker at y={next_ticker_y}")
                                        # If this level is before the next ticker, it belongs to current ticker
                                        if row_center_y < next_ticker_y:
                                            level_ticker = ticker_name
                                            print(f"    ASSIGNED to '{ticker_name}' (between {ticker_y} and {next_ticker_y})")
                                            logger.info(f"INFO:     Row {i+1} at y={row_center_y} assigned to '{ticker_name}' (between y={ticker_y} and y={next_ticker_y})")
                                            break
                                    else:
                                        # This is the last ticker, so all levels below it belong to it
                                        level_ticker = ticker_name
                                        print(f"    ASSIGNED to last ticker '{ticker_name}'")
                                        logger.info(f"INFO:     Row {i+1} at y={row_center_y} assigned to last ticker '{ticker_name}' (below y={ticker_y})")
                                        break

                    # If no ticker found from position, use format-based fallback
                    if not level_ticker:
                        level_ticker = determine_ticker_by_format(value_str, source_image)
                        logger.info(f"INFO:     Row {i+1}: No ticker from position. Fallback returned: {level_ticker}")

                    # VALIDATION: Check value against detected ticker's valid range.
                    # If outside range, try to reconstruct a truncated leading digit
                    # (common OCR issue: NQ 17491 → 7491, leading "1" dropped).
                    if level_ticker and level_ticker in VALID_RANGES:
                        min_val, max_val = VALID_RANGES[level_ticker]
                        if not (min_val <= value <= max_val):
                            # Try prepending "1" to reconstruct truncated NQ/YM values.
                            # OCR commonly drops the leading "1" from 5-digit values,
                            # turning 17491.08 into 7491.08 (4-digit ES-range value).
                            corrected_value = None
                            reconstructed_str = "1" + value_str
                            try:
                                candidate = float(reconstructed_str)
                                if min_val <= candidate <= max_val:
                                    corrected_value = candidate
                            except ValueError:
                                pass

                            if corrected_value is not None:
                                logger.info(
                                    f"INFO:     Row {i+1}: Reconstructed truncated value: "
                                    f"'{value_str}' → '{reconstructed_str}' "
                                    f"({value} → {corrected_value})"
                                )
                                value_str = reconstructed_str
                                value = corrected_value
                            else:
                                logger.warning(
                                    f"WARNING:  Row {i+1}: REJECTED - Value {value} outside "
                                    f"{level_ticker} range ({min_val}-{max_val}). "
                                    f"Attempted reconstruction to {reconstructed_str} also failed. "
                                    f"Level name: '{level_name}'"
                                )
                                continue
                    elif not is_valid_value(value, source_image):
                        ticker_hint = detect_ticker_from_filename(source_image) or detect_ticker_from_value(value) or 'UNKNOWN'
                        expected_range = VALID_RANGES.get(ticker_hint, 'NO MATCH')
                        logger.warning(f"WARNING:  Row {i+1}: REJECTED - Value {value} outside valid {ticker_hint} range {expected_range}")
                        continue

                    levels.append({
                        'name': level_name,
                        'ticker': level_ticker,
                        'group': 'uncategorized',
                        'value': value
                    })
                    logger.info(f"INFO:     Row {i+1}: {level_name} = {value} [Ticker: {level_ticker}]")
                except ValueError as e:
                    logger.debug(f"DEBUG:    Skipped row {i+1}: could not parse value '{value_text}' - Error: {e}")

        logger.info(f"INFO:     ========================================")
        logger.info(f"INFO:     Total levels extracted: {len(levels)}")

        # Count by ticker
        ticker_counts = {}
        for level in levels:
            ticker = level.get('ticker', 'UNKNOWN')
            ticker_counts[ticker] = ticker_counts.get(ticker, 0) + 1

        logger.info("INFO:     LEVELS PER TICKER:")
        # Filter out None keys before sorting
        valid_items = [(ticker, count) for ticker, count in ticker_counts.items() if ticker is not None]
        for ticker, count in sorted(valid_items):
            logger.info(f"INFO:       {ticker}: {count} levels")
        logger.info(f"INFO:     ========================================")

        return levels

    except ImportError as e:
        logger.warning("WARNING: pytesseract not installed. Using basic CV approach.")
        logger.error(f"ImportError details: {e}")
        return []
    except Exception as e:
        logger.error(f"ERROR:    OCR failed: {e}")
        return []


def parse_ocr_data_for_levels(ocr_data: pd.DataFrame, source_image: str = None, tickers: list = None):
    """
    Parses structured OCR data to find price levels and their names.
    tickers should be a list of (ticker, y_position) tuples.
    """
    logger.info("INFO:     Starting OCR parsing...")

    # Filter out low confidence words and empty text - LOWERED to 30 to capture more text in tables
    logger.info(f"INFO:     Total OCR rows before filtering: {len(ocr_data)}")
    ocr_data = ocr_data[(ocr_data.conf > 30) & (ocr_data.text.str.strip() != '')]
    logger.info(f"INFO:     Total OCR rows after confidence filter (>30): {len(ocr_data)}")

    # Ensure all text values are strings
    ocr_data['text'] = ocr_data['text'].astype(str)

    # Find potential prices (numbers with decimals)
    price_pattern = r'^\d+\.\d+$'
    prices = ocr_data[ocr_data.text.str.match(price_pattern, na=False)]

    levels = []

    # Debug: Print all OCR text
    logger.debug(f"DEBUG:    All OCR text: {[str(text) for text in ocr_data.text.tolist()]}")
    logger.debug(f"DEBUG:    Found {len(prices)} potential prices")

    for index, price_row in prices.iterrows():
        price_text = price_row['text']
        price_x = price_row['left']
        price_y = price_row['top']

        logger.debug(f"DEBUG:    Processing price: {price_text} at ({price_x}, {price_y})")

        # Search for text on the same line to the left of the price
        # Increased the search area and tolerance for better name detection
        potential_names_df = ocr_data[
            (ocr_data['left'] < price_x) &
            (ocr_data['left'] > price_x - 500) & # Increased to 500px
            (ocr_data['top'] >= price_y - 20) &   # Increased vertical tolerance
            (ocr_data['top'] <= price_y + 20)
        ]

        logger.debug(f"DEBUG:    Found {len(potential_names_df)} potential name words")

        if not potential_names_df.empty:
            # Sort by horizontal position and join the words
            # Remove rows where 'left' is None/NaN before sorting
            potential_names_df = potential_names_df.dropna(subset=['left'])
            if not potential_names_df.empty:
                sorted_names = potential_names_df.sort_values(by='left')['text'].values
            else:
                sorted_names = []

            # Special handling for BL (Blind Spot) and GEX levels
            # If we see "BL" or "GEX" and a number close together, treat them as "BLX" or "GEX X"
            level_name_parts = []
            i = 0
            while i < len(sorted_names):
                current_upper = str(sorted_names[i]).upper()
                if (current_upper == 'BL' or current_upper == 'GEX') and i + 1 < len(sorted_names):
                    # Check if next item is a number
                    try:
                        next_val = int(sorted_names[i+1])
                        # Combine BL/GEX with the number
                        level_name_parts.append(f"{current_upper} {next_val}")
                        i += 2  # Skip the next item since we combined it
                    except (ValueError, IndexError):
                        # Not a number, just add the current item
                        level_name_parts.append(str(sorted_names[i]))
                        i += 1
                else:
                    level_name_parts.append(str(sorted_names[i]))
                    i += 1

            level_name = ' '.join(str(part) for part in level_name_parts)

            # Fix partial level names
            level_name = fix_partial_level_names(level_name)

            # If we still have just "0dte", try to find context from nearby text
            if level_name.lower() == "0dte":
                # Look for keywords in a wider area
                wider_search = ocr_data[
                    (ocr_data['left'] < price_x) &
                    (ocr_data['left'] > price_x - 800) &
                    (ocr_data['top'] >= price_y - 50) &
                    (ocr_data['top'] <= price_y + 50)
                ]

                if not wider_search.empty:
                    search_text = ' '.join(str(text) for text in wider_search['text'].values).lower()
                    if 'wall' in search_text:
                        level_name = "Gamma Wall 0DTE"
                    elif 'hvl' in search_text:
                        level_name = "HVL 0DTE"
                    elif 'resistance' in search_text:
                        level_name = "Call Resistance 0DTE"
                    elif 'support' in search_text:
                        level_name = "Put Support 0DTE"

            logger.debug(f"DEBUG:    Extracted name: '{level_name}'")
        else:
            # Try a broader search if no names found nearby
            broader_search = ocr_data[
                (ocr_data['left'] < price_x) &
                (ocr_data['left'] > price_x - 800) & # Even broader search
                (ocr_data['top'] >= price_y - 30) &
                (ocr_data['top'] <= price_y + 30)
            ]

            if not broader_search.empty:
                # Remove rows where 'left' is None/NaN before sorting
                broader_search = broader_search.dropna(subset=['left'])
                if not broader_search.empty:
                    sorted_names = broader_search.sort_values(by='left')['text'].values
                else:
                    sorted_names = []

                # Apply the same BL and GEX combination logic
                level_name_parts = []
                i = 0
                while i < len(sorted_names):
                    current_upper = str(sorted_names[i]).upper()
                    if (current_upper == 'BL' or current_upper == 'GEX') and i + 1 < len(sorted_names):
                        try:
                            next_val = int(sorted_names[i+1])
                            level_name_parts.append(f"{current_upper} {next_val}")
                            i += 2
                        except (ValueError, IndexError):
                            level_name_parts.append(str(sorted_names[i]))
                            i += 1
                    else:
                        level_name_parts.append(str(sorted_names[i]))
                        i += 1

                level_name = ' '.join(str(part) for part in level_name_parts)

                # Fix partial level names
                level_name = fix_partial_level_names(level_name)

                logger.debug(f"DEBUG:    Broader search found name: '{level_name}'")
            else:
                level_name = f"Level_{index}" # Fallback name
                logger.debug(f"DEBUG:    Using fallback name: '{level_name}'")

        # Assign ticker: Find the appropriate ticker based on Y position
        # Find the ticker section this level belongs to (nearest ticker above it)
        logger.info(f"=== TICKER ASSIGNMENT DEBUG FOR PRICE {price_text} at y={price_y} ===")
        level_ticker = None

        if tickers and len(tickers) > 0:
            # Check if this level is BEFORE the first bracketed ticker (actual ES section)
            first_ticker_y = tickers[0][1]
            if price_y < first_ticker_y:
                # This level is above all bracketed tickers - use digit count fallback
                level_ticker = determine_ticker_by_format(price_text, source_image)
                logger.info(f"1. Level at y={price_y} is BEFORE first ticker at y={first_ticker_y}. Using fallback: {level_ticker}")
            else:
                # Find the ticker section this level belongs to
                # Use the nearest ticker ABOVE this level (smaller or equal y value)
                for i in range(len(tickers)):
                    ticker_name, ticker_y = tickers[i]
                    # Check if this level is below this ticker
                    if price_y >= ticker_y:
                        # Check if there's a next ticker
                        if i + 1 < len(tickers):
                            next_ticker_y = tickers[i + 1][1]
                            # If this level is before the next ticker, it belongs to current ticker
                            if price_y < next_ticker_y:
                                level_ticker = ticker_name
                                logger.info(f"2. Level at y={price_y} assigned to ticker '{ticker_name}' (between y={ticker_y} and y={next_ticker_y})")
                                break
                        else:
                            # This is the last ticker, so all levels below it belong to it
                            level_ticker = ticker_name
                            logger.info(f"2. Level at y={price_y} assigned to last ticker '{ticker_name}' (below y={ticker_y})")
                            break

        # If no ticker found from position, use format-based fallback
        if not level_ticker:
            level_ticker = determine_ticker_by_format(price_text, source_image)
            logger.info(f"3. No ticker found by position. Fallback determine_ticker_by_format returned: {level_ticker}")

        logger.info(f"FINAL ticker before level creation: {level_ticker}")
        logger.info(f"=== END TICKER DEBUG ===")

        # VALIDATION: Check value against detected ticker's valid range.
        # If outside range, try to reconstruct a truncated leading digit
        # (common OCR issue: NQ 17491 → 7491, leading "1" dropped).
        price_value = float(str(price_text))
        if level_ticker and level_ticker in VALID_RANGES:
            min_val, max_val = VALID_RANGES[level_ticker]
            if not (min_val <= price_value <= max_val):
                # Try prepending "1" to reconstruct truncated NQ/YM values.
                corrected_value = None
                reconstructed_str = "1" + str(price_text).strip()
                try:
                    candidate = float(reconstructed_str)
                    if min_val <= candidate <= max_val:
                        corrected_value = candidate
                except ValueError:
                    pass

                if corrected_value is not None:
                    logger.info(
                        f"INFO:     Reconstructed truncated value: "
                        f"'{price_text}' → '{reconstructed_str}' "
                        f"({price_value} → {corrected_value})"
                    )
                    price_value = corrected_value
                else:
                    logger.warning(
                        f"WARNING:  REJECTED - Value {price_value} outside "
                        f"{level_ticker} range ({min_val}-{max_val}). "
                        f"Attempted reconstruction to {reconstructed_str} also failed. "
                        f"Level name: '{level_name}'"
                    )
                    continue
        elif not is_valid_value(price_value, source_image):
            ticker_hint = detect_ticker_from_filename(source_image) or detect_ticker_from_value(price_value) or 'UNKNOWN'
            expected_range = VALID_RANGES.get(ticker_hint, 'NO MATCH')
            logger.warning(f"WARNING:  REJECTED - Value {price_value} outside valid {ticker_hint} range {expected_range}")
            continue

        level = {
            "name": level_name,
            "ticker": level_ticker,
            "group": "uncategorized",
            "value": price_value
        }
        levels.append(level)
        logger.info(f"INFO:     Created level: {level['name']} @ {level['value']} ticker={level['ticker']}")

    logger.info(f"INFO:     Raw levels before deduplication: {len(levels)}")

    # DEDUPLICATE: Remove duplicate levels with same ticker + value (rounded to 2 decimal places)

    # Keep only the first occurrence (best name match)

    seen = set()

    deduplicated_levels = []

    for level in levels:

        # Round the value to 2 decimal places for duplicate detection to handle OCR precision variations

        rounded_value = round(level['value'], 2)

        key = (level['ticker'], rounded_value)

        if key not in seen:

            seen.add(key)

            deduplicated_levels.append(level)

        else:

            logger.debug(f"DEBUG:    DUPLICATE REMOVED: {level['name']} @ {level['value']} (rounded: {rounded_value}) ticker={level['ticker']}")

    # Apply majority voting to filter outliers
    # If 80%+ of values are in one ticker's range, filter out the rest
    majority_ticker, filtered_levels = detect_majority_ticker(deduplicated_levels)
    if majority_ticker and len(filtered_levels) != len(deduplicated_levels):
        logger.info(f"INFO:     Majority voting filtered: {len(deduplicated_levels)} -> {len(filtered_levels)} levels (detected {majority_ticker})")
        return filtered_levels

    return deduplicated_levels


def fix_partial_level_names(level_name):
    """
    Fixes partial level names by adding missing prefixes based on context.
    Also fixes common OCR misreadings.
    """
    level_name_lower = level_name.lower()

    # === OCR MISREADING CORRECTIONS ===
    # Fix common OCR misreadings where "Put" is read as various garbage
    ocr_put_misreadings = ['wet', 'neat', 'we', 'wut', 'nut', 'net', 'pul', 'puf', 'pui', 'put.', 'pu+', 'pyt', 'ont', '~']
    for misread in ocr_put_misreadings:
        if level_name_lower.startswith(misread + ' '):
            level_name = 'Put ' + level_name[len(misread) + 1:]
            level_name_lower = level_name.lower()
            break
    
    # Fix "spport" -> "Support" and "pport" -> "Support" (OCR dropping letters)
    if 'spport' in level_name_lower:
        level_name = level_name.replace('Spport', 'Support').replace('spport', 'Support')
        level_name_lower = level_name.lower()
    if 'pport' in level_name_lower and 'support' not in level_name_lower:
        level_name = level_name.replace('pport', 'Support')
        level_name_lower = level_name.lower()
    
    # Fix common OCR misreadings where "Call" is read as garbage
    ocr_call_misreadings = ['cali', 'cal!', 'cail', 'cal.', 'coll', 'call.', 'ca11']
    for misread in ocr_call_misreadings:
        if level_name_lower.startswith(misread + ' '):
            level_name = 'Call ' + level_name[len(misread) + 1:]
            level_name_lower = level_name.lower()
            break

    # Handle BL with OCR misreadings of digits
    if level_name_lower.startswith('bl '):
        bl_suffix = level_name[3:].strip()
        bl_suffix_lower = bl_suffix.lower()
        
        # Common OCR misreadings of digits
        ocr_digit_fixes = {
            '/': '7',      # 7 often misread as /
            '\\': '7',     # 7 often misread as \
            '|': '1',      # 1 often misread as |
            '!': '1',      # 1 often misread as !
            'i': '1',      # 1 often misread as i
            'l': '1',      # 1 often misread as l
            'j': '1',      # 1 often misread as j
            'o': '0',      # 0 often misread as o
            'c': '0',      # 0 often misread as c
            'd': '0',      # 0 often misread as d
            's': '5',      # 5 often misread as s
            'z': '2',      # 2 often misread as z
            'b': '8',      # 8 often misread as b
            'e': '8',      # 8 often misread as e
            'g': '9',      # 9 often misread as g
            'q': '9',      # 9 often misread as q
            'a': '4',      # 4 often misread as a
            't': '7',      # 7 often misread as t
            'f': '7',      # 7 often misread as f
            'io': '10',    # 10 misread as io
            'lo': '10',    # 10 misread as lo
            'to': '10',    # 10 misread as to
            'i0': '10',    # 10 misread as i0
            'l0': '10',    # 10 misread as l0
            'ocr_error': '7',  # BL / can become BL OCR_ERROR after earlier cleanup
            'ocr error': '7',
        }
        
        if bl_suffix_lower in ocr_digit_fixes:
            return f"BL {ocr_digit_fixes[bl_suffix_lower]}"
        elif bl_suffix.isdigit():
            return f"BL {bl_suffix}"
        else:
            return 'BL OCR_ERROR'

    # Handle single numbers (likely BL levels)
    if level_name_lower.isdigit():
        return f"BL {level_name_lower}"

    # Handle "Level_X" patterns
    if level_name_lower.startswith('level_'):
        # Extract the number after level_
        parts = level_name_lower.split('_')
        if len(parts) > 1 and parts[1].isdigit():
            return f"BL {parts[1]}"

    # Fix "resistance" -> "call resistance"
    if level_name_lower == "resistance":
        return "call resistance"

    # Fix "support" -> "put support"
    if level_name_lower == "support":
        return "put support"

    # Fix "max" -> "1d max"
    if level_name_lower == "max":
        return "1d max"

    # Fix "min" -> "1d min"
    if level_name_lower == "min":
        return "1d min"

    # Fix "wall" -> "gamma wall"
    if level_name_lower == "wall":
        return "gamma wall"

    # Fix "hvl" -> "hvl"
    if level_name_lower == "hvl":
        return "hvl"

    # Fix "blo" -> "bl"
    if level_name_lower == "blo":
        return "BL"

    # Fix "odte" -> "0dte"
    if level_name_lower == "odte":
        return "0dte"

    # Handle combined names - check these before individual fixes
    if "wall" in level_name_lower and ("odte" in level_name_lower or "0dte" in level_name_lower):
        return "Gamma Wall 0DTE"

    if "hvl" in level_name_lower and ("odte" in level_name_lower or "0dte" in level_name_lower):
        return "HVL 0DTE"

    if "resistance" in level_name_lower and ("odte" in level_name_lower or "0dte" in level_name_lower):
        return "Call Resistance 0DTE"

    if "support" in level_name_lower and ("odte" in level_name_lower or "0dte" in level_name_lower):
        return "Put Support 0DTE"

    # Add 0DTE to existing names if ODTE is detected separately
    if "odte" in level_name_lower and "0dte" not in level_name_lower:
        # Replace odte with 0dte
        level_name = level_name.replace("odte", "0dte")
    
    # Fix truncation " OD" -> " ODTE"
    if level_name.endswith(' OD'):
        level_name = level_name[:-3] + ' ODTE'
    elif level_name.endswith(' OD '):
        level_name = level_name.replace(' OD ', ' ODTE ')
    elif 'Call Resistance OD' in level_name and 'ODTE' not in level_name:
        level_name = level_name.replace('Call Resistance OD', 'Call Resistance ODTE')
    elif 'Put Support OD' in level_name and 'ODTE' not in level_name:
        level_name = level_name.replace('Put Support OD', 'Put Support ODTE')

    return level_name

def extract_ticker_from_ocr(ocr_data):
    """
    Extracts ALL ticker symbols from OCR data by looking for tickers in brackets.
    Returns a list of tuples: (ticker, y_position) sorted by y_position.
    Handles contract codes like (NQZ2025), (ESZ2025), etc.
    """
    logger.debug("DEBUG:    Extracting ALL tickers from OCR data...")

    # Filter for text with high confidence - LOWERED to 30 to capture more tickers
    text_data = ocr_data[(ocr_data.conf > 30) & (ocr_data.text.str.strip() != '')]

    # Look for ticker patterns in brackets - can include contract codes like (NQZ2025), (ESZ2025)
    # Pattern matches (TICKER) or (TICKERMONTHYEAR) format
    # Match 2-3 letters only: NQ, ES, SPY, QQQ, SPX (not NQZ)
    ticker_pattern = r'\(([A-Z]{2,3})(?:[A-Z]\d+)?\)'

    # Debug: Print all text to see what we're working with
    all_text = [str(text) for text in text_data['text'].tolist()]
    print(f"=== OCR TEXT FOR TICKER EXTRACTION ===")
    print(f"All text: {all_text}")
    logger.info(f"INFO:     All OCR text for ticker extraction: {all_text}")

    tickers = []

    # Find ALL ticker matches in brackets
    # Also check across multiple adjacent words in case the bracket text is split
    for _, row in text_data.iterrows():
        text = row['text'].strip()
        # Use IGNORECASE to match both (SPY) and (spy)
        match = re.search(ticker_pattern, text, re.IGNORECASE)
        if match:
            ticker = match.group(1).upper()  # Ensure uppercase
            y_position = row['top']
            tickers.append((ticker, y_position))
            print(f"FOUND TICKER: {ticker} from '{text}' at y={y_position}")
            logger.info(f"INFO:     Found ticker in OCR: {ticker} from text '{text}' at y={y_position}")

    # ADDITIONAL: Try to find tickers by combining nearby text on same line

    # This handles cases where "(ESZ2025)" might be read as separate words

    if not tickers:

        print("No direct bracket matches. Trying to combine nearby text...")
        logger.info("INFO:     No direct bracket matches. Trying to combine nearby text...")

        # Group text by line (similar y positions)

        lines = {}

        for _, row in text_data.iterrows():

            y = row['top']

            # Group texts within 10 pixels vertically

            line_key = y // 10

            if line_key not in lines:

                lines[line_key] = []

            lines[line_key].append((row['left'], row['text'].strip()))



        # Combine text on each line and search for ticker patterns

        for line_key, texts in lines.items():

            # Filter out any tuples where the first element (left position) might be None/NaN
            texts = [(left, text) for left, text in texts if left is not None]

            # Sort by left position
            texts.sort(key=lambda x: x[0])

            combined_text = ' '.join(text for _, text in texts)

            logger.debug(f"DEBUG:    Combined line text: '{combined_text}'")



            match = re.search(ticker_pattern, combined_text)

            if match:

                ticker = match.group(1)

                y_position = line_key * 10  # Approximate y position

                tickers.append((ticker, y_position))

                logger.debug(f"DEBUG:    Found ticker from combined text: {ticker} at y~{y_position}")

                # Check for OCR artifacts that might be ticker markers
                # Common OCR misreads: '|' instead of '(SPX)', 'I' instead of '(', etc.
                artifact_text = combined_text.strip().upper()
                
                # FIRST: Check for ticker keywords even WITHOUT brackets in header-like text
                # This handles cases where (SPY) gets lost during threshold processing but the word SPY remains
                # Check if this looks like a header line (contains words like "Key", "Levels", "From", "Value", "Calcultated")
                is_header_line = any(keyword in artifact_text for keyword in ['KEY', 'LEVELS', 'FROM', 'VALUE', 'CALCUL'])
                
                if is_header_line:
                    # Check for unbracketed ticker keywords in header
                    if 'SPY' in artifact_text or '5PY' in artifact_text:
                        ticker = 'SPY'
                        y_position = line_key * 10
                        tickers.append((ticker, y_position))
                        print(f"FOUND SPY from header text: '{combined_text}'")
                        logger.info(f"INFO:     Found SPY from header text: '{combined_text}'")
                        continue
                    elif 'QQQ' in artifact_text or 'QOQ' in artifact_text:
                        ticker = 'QQQ'
                        y_position = line_key * 10
                        tickers.append((ticker, y_position))
                        print(f"FOUND QQQ from header text: '{combined_text}'")
                        logger.info(f"INFO:     Found QQQ from header text: '{combined_text}'")
                        continue
                    elif 'SPX' in artifact_text or '5PX' in artifact_text:
                        ticker = 'SPX'
                        y_position = line_key * 10
                        tickers.append((ticker, y_position))
                        print(f"FOUND SPX from header text: '{combined_text}'")
                        logger.info(f"INFO:     Found SPX from header text: '{combined_text}'")
                        continue

                # Check for SPX specific patterns (sometimes OCR reads (SPX) as (5PX), (SPK), etc)
                if 'SPX' in artifact_text or '5PX' in artifact_text or 'SPK' in artifact_text or 'S P X' in artifact_text or 'SP)' in artifact_text:
                    ticker = 'SPX'
                    y_position = line_key * 10
                    tickers.append((ticker, y_position))
                    logger.debug(f"DEBUG:    Found SPX from fuzzy match in: '{combined_text}'")
                    continue

                # Check for SPY specific patterns (sometimes OCR reads (SPY) as (5PY), (SPV), (5P)', etc)
                if 'SPY' in artifact_text or '5PY' in artifact_text or 'SPV' in artifact_text or 'S P Y' in artifact_text or 'PY)' in artifact_text or '5P)' in artifact_text:
                    ticker = 'SPY'
                    y_position = line_key * 10
                    tickers.append((ticker, y_position))
                    logger.debug(f"DEBUG:    Found SPY from fuzzy match in: '{combined_text}'")
                    continue

                # Check for QQQ specific patterns (sometimes OCR reads (QQQ) as (QOQ), (Q0Q), (000), etc)
                if 'QQQ' in artifact_text or 'QOQ' in artifact_text or 'Q0Q' in artifact_text or 'Q Q Q' in artifact_text or 'OQQ' in artifact_text or '000' in artifact_text:
                    ticker = 'QQQ'
                    y_position = line_key * 10
                    tickers.append((ticker, y_position))
                    logger.debug(f"DEBUG:    Found QQQ from fuzzy match in: '{combined_text}'")
                    continue

                if '|' in artifact_text or 'I' in artifact_text or '1I' in artifact_text or 'II' in artifact_text or 'I)' in artifact_text:
                    # 1. Check for ISOLATED artifact first (strong SPX indicator in headers)
                    # If it's just a pipe '|' or 'I' on its own line (header artifact), it's likely SPX
                    if artifact_text.strip() in ['|', 'I', '1I', 'II', 'I)']:
                         ticker = 'SPX'
                         y_position = line_key * 10
                         tickers.append((ticker, y_position))
                         logger.debug(f"DEBUG:    Guessed ticker {ticker} from isolated artifact in: '{combined_text}'")
                         continue

                    # 2. Look for context clues to determine likely ticker
                    if any(level_type in artifact_text for level_type in ['BL', 'GAMMA', 'WALL', 'GEX', 'HVL']):
                        ticker = 'ES'
                        y_position = line_key * 10
                        tickers.append((ticker, y_position))
                        logger.debug(f"DEBUG:    Guessed ticker {ticker} from OCR artifact and context in: '{combined_text}' at y~{y_position}")

                    elif 'KEY LEVELS' in artifact_text or 'VALUE' in artifact_text:
                         # Header row with artifact -> Likely SPX as ES headers are cleaner/different in this batch
                         ticker = 'SPX'
                         y_position = line_key * 10
                         tickers.append((ticker, y_position))
                         logger.debug(f"DEBUG:    Guessed ticker {ticker} from Header artifact in: '{combined_text}'")

                    elif any(level_type in artifact_text for level_type in ['GAP', 'WEEKLY', 'MONTHLY']):

                        # These patterns might suggest other tickers, but default to common ones

                        ticker = 'NQ'  # Default to another common ticker if ES context not clear

                        y_position = line_key * 10

                        tickers.append((ticker, y_position))

                        logger.debug(f"DEBUG:    Guessed ticker {ticker} from OCR artifact and alternative context in: '{combined_text}' at y~{y_position}")

    # Filter out any tuples where the second element (y_position) might be None/NaN
    tickers = [(ticker, y_pos) for ticker, y_pos in tickers if y_pos is not None]
    # Sort by y_position (top to bottom)
    tickers.sort(key=lambda x: x[1])

    if tickers:
        logger.debug(f"DEBUG:    Found {len(tickers)} tickers: {tickers}")
        return tickers
    else:
        logger.debug("DEBUG:    No bracketed tickers found in OCR data")
        return []


def determine_ticker_by_format(value_str, source_image=None):
    """
    Determines ticker based on value format - used when no ticker sections found in OCR.
    Enhanced to use price ranges to distinguish between ES and NQ when digit count is ambiguous
    after slash-digit correction.
    """
    logger.debug(f"DEBUG:    FALLBACK: Determining ticker by number format: {value_str}")

    # Clean the number string by removing special characters
    cleaned = re.sub(r'[^0-9.]', '', value_str)
    logger.debug(f"DEBUG:    FALLBACK: Cleaned number: {cleaned}")

    try:
        numeric_value = float(cleaned)
        logger.debug(f"DEBUG:    FALLBACK: numeric value: {numeric_value}")
    except ValueError:
        logger.debug(f"DEBUG:    FALLBACK: Could not convert {cleaned} to float")
        return None

    # Determine number of digits in the integer part
    integer_part = int(numeric_value)
    digits = len(str(integer_part))

    # Check filename first for strong hint
    filename_ticker = None
    if source_image:
        fname = source_image.lower()
        if 'nq' in fname:
            filename_ticker = 'NQ'
        elif 'es' in fname:
            filename_ticker = 'ES'
        elif 'spx' in fname:
            filename_ticker = 'SPX'

    # Use price ranges to distinguish between tickers when digit count is ambiguous
    # After slash-digit correction, a 4-digit ES number (like 4800.x) might appear as 5-digits
    # if a slash is misread as part of the number (e.g., "48/00" could be misprocessed)

    # Typical price ranges:
    # ES: usually 4000-5100 range (as of late 2024/early 2025)
    # NQ: usually 15000-19000+ range (as of late 2024/early 2025)
    # SPX: usually 4000-5100 range (similar to ES)

    if digits == 5:  # Usually NQ, but could be corrected ES
        if 14000 <= numeric_value <= 20000:  # NQ range
            if filename_ticker and filename_ticker != 'NQ':
                logger.warning(f"Mismatch: 5 digits in NQ range but file indicates {filename_ticker}")
            return 'NQ'
        elif 4000 <= numeric_value <= 6000:  # ES/SPX range - likely corrected ES
            if filename_ticker == 'SPX':
                return 'SPX'
            else:
                return 'ES'
        else:
            # If it's 5 digits but outside expected ranges, default to NQ
            if filename_ticker and filename_ticker != 'NQ':
                logger.warning(f"Mismatch: 5 digits outside known ranges but file indicates {filename_ticker}")
            return 'NQ'

    elif digits == 4:  # ES, SPX or smaller NQ values
        if 4000 <= numeric_value <= 6000:  # ES/SPX range
            if filename_ticker == 'SPX':
                return 'SPX'
            else:
                return 'ES'
        elif 14000 <= numeric_value <= 19000:  # NQ range (if it got truncated)
            return 'NQ'
        else:
            # For other 4-digit ranges, use filename hint or default to ES
            if filename_ticker:
                return filename_ticker
            else:
                # Default assumption for non-standard ranges
                return 'ES'

    elif digits == 3:  # SPY/QQQ range (prices like 400-650)
        # SPY typically trades in the ~550-610 range (as of late 2024/2025)
        # QQQ typically trades in the ~500-550 range
        if 400 <= numeric_value <= 650:
            # Check filename for QQQ hint, otherwise default to SPY
            if filename_ticker == 'QQQ':
                return 'QQQ'
            else:
                return 'SPY'
        else:
            # For out-of-range 3-digit values, use filename hint or default to SPY
            if filename_ticker:
                return filename_ticker
            else:
                return 'SPY'

    if filename_ticker:
        return filename_ticker

    # Final fallback for any unhandled cases - default to SPY
    return 'SPY'