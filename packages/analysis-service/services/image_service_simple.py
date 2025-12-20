import cv2
import numpy as np
import pytesseract
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_levels_from_image(image_bytes: bytes, source_image: str = None):
    """Simple OCR extraction for 2-column tables with dark backgrounds"""
    logger.info(f"Processing image: {source_image}")
    
    try:
        # Convert bytes to image
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Check if dark background and invert
        mean_val = np.mean(gray)
        if mean_val < 128:
            logger.info("Dark background detected - inverting")
            gray = cv2.bitwise_not(gray)
        
        # Scale 2x
        scale = 2
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        
        # Threshold
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        
        # OCR
        logger.info("Running OCR...")
        config = r'--oem 3 --psm 6'
        text = pytesseract.image_to_string(thresh, config=config)
        
        logger.info(f"OCR text extracted (first 200 chars): {text[:200]}")
        
        # Parse simple format
        levels = []
        lines = text.strip().split('\n')
        
        # Detect ticker from filename
        ticker = "UNKNOWN"
        if source_image:
            fn = os.path.basename(source_image).upper()
            if 'SPY' in fn: ticker = 'SPY'
            elif 'QQQ' in fn: ticker = 'QQQ'
            elif 'NQ' in fn or 'NASDAQ' in fn: ticker = 'NQ'
            elif 'ES' in fn or 'SP500' in fn: ticker = 'ES'
            elif 'SPX' in fn: ticker = 'SPX'
        
        logger.info(f"Detected ticker: {ticker}")
        
        for line in lines:
            line = line.strip()
            if not line or 'Level' in line or 'Value' in line:
                continue
            
            # Split by whitespace or tabs
            parts = line.split()
            if len(parts) >= 2:
                # First parts = level name, last part = value
                value_str = parts[-1].replace(',', '').replace('$', '')
                name = ' '.join(parts[:-1])
                
                try:
                    value = float(value_str)
                    levels.append({
                        'name': name,
                        'ticker': ticker,
                        'group': 'uncategorized',
                        'value': value
                    })
                    logger.info(f"Extracted: {name} = {value}")
                except ValueError:
                    continue
        
        logger.info(f"Total levels extracted: {len(levels)}")
        return levels
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return []
