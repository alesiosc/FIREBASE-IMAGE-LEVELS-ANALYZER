import sys
sys.path.append('D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\analysis-service')

from services.image_service import determine_ticker_by_format

# Test the ticker determination function with specific ES and NQ cases
test_numbers = [
    "22274.0",    # Should be NQ (5 digits before decimal)
    "22274",      # Should be NQ (5 digits)
    "4123.5",     # Should be ES (4 digits before decimal)
    "4123",       # Should be ES (4 digits)
    "2227.43",    # Should be ES (4 digits before decimal)
    "3456.78",    # Should be ES (4 digits before decimal)
    "1234.56",    # Should be ES (4 digits before decimal)
    "450.0",      # Should be SPY (3 digits before decimal)
    "450",        # Should be SPY (3 digits)
]

print("Testing ticker determination by format:")
print("="*50)
for num in test_numbers:
    ticker = determine_ticker_by_format(num)
    print(f"Number: {num:>10} -> Ticker: {ticker}")

print("\n" + "="*50)
print("Additional test cases:")

# Test edge cases
test_cases = [
    ("The NQ level is 22274.0 today", "NQ"),
    ("ES level at 4123.5", "ES"),
    ("SPY around 450.0", "SPY"),
]

from services.image_service import parse_ocr_text_for_levels

for text, expected in test_cases:
    result = parse_ocr_text_for_levels(text)
    if result:
        actual_ticker = result[0]["ticker"]
        status = "✓" if actual_ticker == expected else "✗"
        print(f"{status} Text: '{text}' -> Ticker: {actual_ticker} (expected: {expected})")
    else:
        print(f"✗ Text: '{text}' -> No results found")