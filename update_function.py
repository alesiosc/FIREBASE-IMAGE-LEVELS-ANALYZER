#!/usr/bin/env python3
"""
Script to update the determine_ticker_by_format function with the improved logic from 10-CONTEXT.md
"""

def main():
    file_path = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER\packages\analysis-service\services\image_service.py"
    
    # Read the current file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # The new improved function
    new_function = '''def determine_ticker_by_format(value_str, source_image=None):
    """
    Determines ticker based on value format - used when no ticker sections found in OCR.
    """
    logger.debug(f"DEBUG:    FALLBACK: Determining ticker by number format: {value_str}")
    
    # Clean the number string by removing special characters
    cleaned = re.sub(r'[^0-9.]', '', value_str)
    try:
        numeric_value = float(cleaned)
    except ValueError:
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

    if digits == 5:  # 5-digit numbers = NQ
        if filename_ticker and filename_ticker != 'NQ':
             logger.warning(f"DEBUG:    FALLBACK: Mismatch: 5 digits but file indicates {filename_ticker}")
        return 'NQ'

    elif digits == 4:  # 4-digit numbers = ES or SPX
        if filename_ticker == 'SPX':
            return 'SPX'
        return 'ES'  # Default to ES if no hint or ES hint

    if filename_ticker:
        return filename_ticker

    # For 3-digit and other numbers (when no filename hint for specific ticker), return None
    # This ensures 3-digit numbers are ignored when no header ticker exists, preventing them from being assigned to ES
    return None'''
    
    # Find and replace the function
    import re
    # Pattern to match the old function
    pattern = r'(def determine_ticker_by_format.*?)(?=^def|\Z)'
    
    def replace_func(match):
        old_func = match.group(1)
        # Keep the function signature and docstring, but replace the body
        # Actually, let's replace the whole function
        return new_function
    
    # Replace the function
    updated_content = re.sub(pattern, replace_func, content, flags=re.DOTALL|re.MULTILINE)
    
    # Write back to the file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(updated_content)
    
    print("Function updated successfully!")

if __name__ == "__main__":
    main()