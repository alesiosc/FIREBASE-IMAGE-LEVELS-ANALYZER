import sys
sys.path.append('D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\analysis-service')

from services.image_service import parse_ocr_text_for_levels

# Test the specific scenario that was problematic
test_text = '222743'
print('Testing original problematic case:')
print(f'Input: {test_text}')
result = parse_ocr_text_for_levels(test_text)
if result:
    for level in result:
        print(f'  Result - Name: {level["name"]}, Ticker: {level["ticker"]}, Value: {level["value"]}')
else:
    print('  -> No levels detected')

# Test 5-digit number (should be NQ)
test_text2 = '22274.0'
print(f'\nTesting 5-digit number (should be NQ):')
print(f'Input: {test_text2}')
result2 = parse_ocr_text_for_levels(test_text2)
if result2:
    for level in result2:
        print(f'  Result - Name: {level["name"]}, Ticker: {level["ticker"]}, Value: {level["value"]}')
else:
    print('  -> No levels detected')

# Test 4-digit number (should be ES)
test_text3 = '4123.5'
print(f'\nTesting 4-digit number (should be ES):')
print(f'Input: {test_text3}')
result3 = parse_ocr_text_for_levels(test_text3)
if result3:
    for level in result3:
        print(f'  Result - Name: {level["name"]}, Ticker: {level["ticker"]}, Value: {level["value"]}')
else:
    print('  -> No levels detected')