import sys
sys.path.append('D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\analysis-service')

from services.image_service import parse_ocr_text_for_levels

# Test the specific case we're most concerned with
print('Testing specific OCR error case:')
print('Input: "222743" (likely OCR of "22274.0" where the decimal became "43")')

# Let's also test if "22274" (5 digits) would be handled properly
test_cases = [
    '22274',    # 5 digits without decimal - should be NQ
    '222743',   # This might be "22274.0" where the decimal was OCR'd as "43"
    '4123',     # 4 digits without decimal - should be ES
    '22274.0',  # Original correct format - should be NQ
]

for test in test_cases:
    print(f'\nInput: "{test}"')
    result = parse_ocr_text_for_levels(test)
    if result:
        for level in result:
            print(f'  -> Result: Name={level[\"name\"]}, Ticker={level[\"ticker\"]}, Value={level[\"value\"]}')
    else:
        print('  -> No levels detected')