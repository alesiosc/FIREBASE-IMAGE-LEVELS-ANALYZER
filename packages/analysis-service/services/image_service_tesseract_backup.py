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
        return result
    except Exception as e:
        logger.error(f"ERROR:    Failed to extract levels from image: {e}")
        return []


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
        logger.debug("DEBUG:    Preprocessing image (grayscale and threshold)...")
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply binary threshold with Otsu's method for automatic threshold detection
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)

        # Use OCR to extract structured data with a specific Page Segmentation Mode
        # PSM 3 = Fully automatic page segmentation, but no OSD (best for mixed layouts)
        # PSM 4 = Assume a single column of text of variable sizes (good for tables)
        # PSM 6 = Assume a single uniform block of text
        # Trying PSM 3 for better automatic detection of multiple table sections
        logger.debug("DEBUG:    Performing OCR with PSM 3 (fully automatic)...")
        custom_config = r'--oem 3 --psm 3'
        ocr_data = pytesseract.image_to_data(thresh, config=custom_config, output_type=pytesseract.Output.DATAFRAME)
        logger.debug(f"DEBUG:    OCR extracted data shape: {ocr_data.shape}")

        # Extract ALL tickers from OCR data
        tickers = extract_ticker_from_ocr(ocr_data)
        logger.info(f"INFO:     Extracted {len(tickers)} tickers from OCR: {tickers}")
        
        # If no tickers in OCR, try to extract from filename (as a fallback ticker list)
        if not tickers and source_image:
            # Extract ticker from filename
            filename = os.path.basename(source_image).lower()
            ticker = None
            if 'spy' in filename:
                ticker = 'SPY'
            elif 'qqq' in filename:
                ticker = 'QQQ'
            elif 'nq' in filename:
                ticker = 'NQ'
            elif 'es' in filename:
                ticker = 'ES'
            
            if ticker:
                # Create a single ticker entry with y=0 (applies to whole image)
                tickers = [(ticker, 0)]
                logger.info(f"INFO:     Extracted ticker from filename: {ticker}")
        
        # Debug: Print all OCR text to see what we're working with
        all_text = ' '.join(str(text) for text in ocr_data['text'].tolist())
        logger.info(f"INFO:     All OCR text: {all_text[:200]}...")  # First 200 chars

        # Parse the data to find price levels and their names
        logger.debug("DEBUG:    Parsing OCR data for levels...")
        levels = parse_ocr_data_for_levels(ocr_data, source_image, tickers)
        logger.info(f"INFO:     Parsed {len(levels)} levels from OCR data")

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
    
    # Filter out low confidence words and empty text - LOWERED from 60 to 50 to capture more text
    ocr_data = ocr_data[(ocr_data.conf > 50) & (ocr_data.text.str.strip() != '')]
    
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
            sorted_names = potential_names_df.sort_values(by='left')['text'].values
            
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
                sorted_names = broader_search.sort_values(by='left')['text'].values
                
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

        level = {
            "name": level_name,
            "ticker": level_ticker,
            "group": "uncategorized",
            "value": float(str(price_text))
        }
        levels.append(level)
        logger.info(f"INFO:     Created level: {level['name']} @ {level['value']} ticker={level['ticker']}")

    logger.info(f"INFO:     Returning {len(levels)} levels")
    return levels


def fix_partial_level_names(level_name):
    """
    Fixes partial level names by adding missing prefixes based on context.
    """
    level_name_lower = level_name.lower()
    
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
    
    return level_name

def extract_ticker_from_ocr(ocr_data):
    """
    Extracts ALL ticker symbols from OCR data by looking for tickers in brackets.
    Returns a list of tuples: (ticker, y_position) sorted by y_position.
    Handles contract codes like (NQZ2025), (ESZ2025), etc.
    """
    logger.debug("DEBUG:    Extracting ALL tickers from OCR data...")
    
    # Filter for text with high confidence - LOWERED from 60 to 50 to capture more tickers
    text_data = ocr_data[(ocr_data.conf > 50) & (ocr_data.text.str.strip() != '')]
    
    # Look for ticker patterns in brackets - can include contract codes like (NQZ2025), (ESZ2025)
    # Pattern matches (TICKER) or (TICKERMONTHYEAR) format
    # Match 2-3 letters only: NQ, ES, SPY, QQQ, SPX (not NQZ)
    ticker_pattern = r'\(([A-Z]{2,3})(?:[A-Z]\d+)?\)'
    
    # Debug: Print all text to see what we're working with
    all_text = [str(text) for text in text_data['text'].tolist()]
    logger.debug(f"DEBUG:    All OCR text for ticker extraction: {all_text}")
    
    tickers = []
    
    # Find ALL ticker matches in brackets
    for _, row in text_data.iterrows():
        text = row['text'].strip()
        match = re.search(ticker_pattern, text)
        if match:
            ticker = match.group(1)
            y_position = row['top']
            tickers.append((ticker, y_position))
            logger.debug(f"DEBUG:    Found ticker in OCR: {ticker} from text '{text}' at y={y_position}")
    
    # Sort by y_position (top to bottom)
    tickers.sort(key=lambda x: x[1])
    
    if tickers:
        logger.debug(f"DEBUG:    Found {len(tickers)} tickers: {tickers}")
        return tickers
    else:
        logger.debug("DEBUG:    No bracketed tickers found in OCR data")
        return []


def determine_ticker_by_format(number_str: str, source_image: str = None):
    """
    Determines the ticker symbol based on the number format.
    ONLY used as fallback when no ticker found in OCR data.
    """
    logger.debug(f"DEBUG:    FALLBACK: Determining ticker by number format: {number_str}")
    
    # For blind spot tables, prioritize number format over filename
    # since the filename indicates table type, not individual level tickers
    
    try:
        # Remove any commas and convert to float for analysis
        clean_number = number_str.replace(',', '')
        numeric_value = float(clean_number)
        logger.debug(f"DEBUG:    FALLBACK: Cleaned number: {clean_number}, numeric value: {numeric_value}")
        
        # PRIMARY LOGIC FOR BLIND SPOT TABLES:
        # For trading charts without explicit ticker symbols, distinguish by number of digits:
        # 5 digits before decimal = NQ (E-mini Nasdaq), e.g., 22274.0
        # 4 digits before decimal = ES (E-mini S&P 500), e.g., 4123.5
        # 3 digits before decimal = SPY/QQQ (typically 100-600 range)
        if '.' in number_str:
            integer_part = number_str.split('.')[0]
            logger.debug(f"DEBUG:    FALLBACK: Integer part: {integer_part}, length: {len(integer_part)}")
            if len(integer_part) == 5:  # Example: 22274.0
                logger.debug("DEBUG:    FALLBACK: 5-digit number -> NQ (blind spot table)")
                return "NQ"  # E-mini Nasdaq futures (for 5-digit numbers)
            elif len(integer_part) == 4:  # Example: 4123.5
                logger.debug("DEBUG:    FALLBACK: 4-digit number -> ES (blind spot table)")
                return "ES"  # E-mini S&P 500 futures (for 4-digit numbers)
            elif len(integer_part) == 3:  # Example: 450.0
                # Check filename for hints if available
                if source_image:
                    filename_lower = source_image.lower()
                    if 'qqq' in filename_lower:
                        logger.debug("DEBUG:    FALLBACK: 3-digit number, QQQ in filename -> QQQ")
                        return "QQQ"
                    elif 'spy' in filename_lower:
                        logger.debug("DEBUG:    FALLBACK: 3-digit number, SPY in filename -> SPY")
                        return "SPY"
                # Default to SPY for 3-digit numbers in this range
                logger.debug("DEBUG:    FALLBACK: 3-digit number in 100-600 range -> SPY")
                return "SPY"
        # For numbers without decimals, use length to determine ticker
        elif len(number_str) == 5:
            logger.debug("DEBUG:    FALLBACK: 5-character number without decimal -> NQ")
            return "NQ"  # E-mini Nasdaq futures (for 5-digit numbers)
        elif len(number_str) == 4:
            logger.debug("DEBUG:    FALLBACK: 4-character number without decimal -> ES")
            return "ES"   # E-mini S&P 500 futures (for 4-digit numbers)
        elif len(number_str) == 3:
            try:
                num_val = float(number_str)
                if 100 <= num_val <= 600:
                    logger.debug("DEBUG:    FALLBACK: 3-character number in 100-600 range -> SPY")
                    return "SPY"
            except:
                pass
        
        # For all other cases, default to SPY
        logger.debug("DEBUG:    FALLBACK: Defaulting to SPY")
        return "SPY"
    except ValueError as e:
        # If conversion fails, default to SPY
        logger.error(f"ERROR:    Failed to convert {number_str} to float: {e}")
        logger.debug("DEBUG:    FALLBACK: Defaulting to SPY due to conversion error")
        return "SPY"
