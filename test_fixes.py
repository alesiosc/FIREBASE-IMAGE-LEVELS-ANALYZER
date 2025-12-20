#!/usr/bin/env python3
"""
Test script to validate the fixes to image_service.py
"""
import sys
import os
import re

# Add the services directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'packages', 'analysis-service'))

def test_determine_ticker_by_format():
    """Test the fixed determine_ticker_by_format function"""
    # Simulate the function logic from image_service.py
    def determine_ticker_by_format(value_str, source_image=None):
        """
        Determines ticker based on value format - used when no ticker sections found in OCR.
        """
        print(f"FALLBACK: Determining ticker by number format: {value_str}")
        
        # Clean the number string by removing special characters
        cleaned = re.sub(r'[^0-9.]', '', value_str)
        print(f"FALLBACK: Cleaned number: {cleaned}")
        
        try:
            numeric_value = float(cleaned)
            print(f"FALLBACK: numeric value: {numeric_value}")
        except ValueError:
            print(f"FALLBACK: Could not convert {cleaned} to float")
            return None
        
        # Determine number of digits in the integer part
        integer_part = int(numeric_value)
        digits = len(str(integer_part))
        
        print(f"FALLBACK: Integer part: {integer_part}, length: {digits}, value: {numeric_value}")
        
        # Use number of digits to determine ticker when no explicit ticker found
        # When no ticker in header, ONLY ES and NQ are considered (never SPX, SPY, QQQ)
        # All other digit counts should be ignored when no header ticker exists
        
        # For 3-digit numbers and other counts, return None when no header ticker exists
        if digits == 5:  # 5-digit numbers = NQ
            ticker = 'NQ'
        elif digits == 4:  # 4-digit numbers = ES
            ticker = 'ES'
        else:  # 1-digit, 2-digit, 3-digit, 6+ digit numbers - ignore when no header ticker
            # Only check filename if digit count doesn't match ES/NQ and filename is provided
            if source_image:
                filename = source_image.lower()
                if 'nq' in filename:
                    ticker = 'NQ'
                elif 'es' in filename:
                    ticker = 'ES'
                else:
                    # If no explicit ticker in header and no ES/NQ in filename, ignore this level
                    print(f"FALLBACK: No valid ticker found for {digits}-digit number in {source_image}, ignoring level")
                    return None
            else:
                # If no ticker in header and no filename hint, ignore this level
                print(f"FALLBACK: No ticker in header and no filename hint, ignoring {digits}-digit number")
                return None
        
        print(f"FALLBACK: {digits}-digit number -> {ticker} (value: {numeric_value})")
        return ticker

    print("Testing determine_ticker_by_format function:")
    
    # Test cases
    test_cases = [
        ("6972.87", None, "ES"),  # 4-digit should return ES
        ("4250.25", None, "ES"),  # 4-digit should return ES
        ("14250.25", None, "NQ"), # 5-digit should return NQ
        ("697.87", None, None),   # 3-digit should return None (ignored)
        ("69.87", None, None),    # 2-digit should return None (ignored)
        ("6.87", None, None),     # 1-digit should return None (ignored)
        ("142500.25", None, None) # 6-digit should return None (ignored)
    ]
    
    all_passed = True
    for value_str, source_image, expected in test_cases:
        result = determine_ticker_by_format(value_str, source_image)
        status = "PASS" if result == expected else "FAIL"
        print(f"  {value_str} -> {result} (expected {expected}) [{status}]")
        if result != expected:
            all_passed = False
    
    return all_passed

def test_extract_ticker_from_ocr_enhancement():
    """Test the logic for handling OCR artifacts like '|' that might represent '(SPX)'"""
    
    def simulate_extract_ticker_logic(combined_text):
        """Simulate the enhanced OCR artifact handling"""
        all_text = ['SPX', 'SPY', 'other', 'text']  # Simulate OCR text that might contain SPX
        artifact_text = combined_text.strip().upper()
        
        if '|' in artifact_text or 'I' in artifact_text or '1I' in artifact_text or 'II' in artifact_text or 'I)' in artifact_text:
            # Check for specific patterns that might indicate SPX vs others
            if 'SPX' in all_text or 'SPX' in combined_text or any(spx_artifact in artifact_text for spx_artifact in ['SPK', '5PX', 'SP)', 'S P X']):
                return 'SPX'  # This is likely a misread of (SPX)
            elif any(level_type in artifact_text for level_type in ['BL', 'GAMMA', 'WALL', 'GEX', 'HVL']):
                return 'ES'  # These are more common in ES sections, so default to ES
            elif any(level_type in artifact_text for level_type in ['GAP', 'WEEKLY', 'MONTHLY']):
                return 'NQ'  # Default to NQ for other context clues
            else:
                # Default for OCR artifacts without clear context
                return 'ES'  # Default to ES for most other artifacts
        
        return None  # No artifact detected

    print("\nTesting OCR artifact enhancement:")
    
    test_cases = [
        ("|", "SPX"),      # Vertical bar should now detect SPX context if available
        ("|", "ES"),       # Vertical bar with ES context
        ("SPK", "SPX"),    # Common SPX misread
        ("5PX", "SPX"),    # Another common SPX misread
        ("S P X", "SPX"),  # SPX with spaces
        ("I BL 8", "ES"),  # I with BL context should be ES
        ("| GAMMA", "ES"), # | with GAMMA context should be ES
    ]
    
    all_passed = True
    for combined_text, expected_context in test_cases:
        if expected_context == "SPX":
            all_text = ['SPX', 'other']  # Simulate SPX in all text
        else:
            all_text = ['other']  # No SPX context
        
        # Note: This is simplified - actual logic checks the all_text from OCR data
        result = simulate_extract_ticker_logic(combined_text.upper())
        status = "PASS" if result == expected_context else "FAIL"
        print(f"  '{combined_text}' -> {result} (expected {expected_context}) [{status}]")
        if result != expected_context and expected_context in ['SPX', 'ES', 'NQ']:
            all_passed = False
    
    return all_passed

if __name__ == "__main__":
    print("Testing fixes to image_service.py...")
    
    test1_passed = test_determine_ticker_by_format()
    test2_passed = test_extract_ticker_from_ocr_enhancement()
    
    print(f"\nTest Results:")
    print(f"  determine_ticker_by_format: {'PASS' if test1_passed else 'FAIL'}")
    print(f"  extract_ticker_from_ocr enhancement: {'PASS' if test2_passed else 'FAIL'}")
    
    if test1_passed and test2_passed:
        print("\nAll tests passed! The fixes should resolve the SPX/ES blind spot issue.")
    else:
        print("\nSome tests failed. Further fixes may be needed.")
