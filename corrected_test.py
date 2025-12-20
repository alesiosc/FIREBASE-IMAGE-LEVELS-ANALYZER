import sys
import os
sys.path.append('D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\analysis-service')

from services.image_service import parse_ocr_text_for_levels

print('Testing the OCR parsing function directly...')

# Test with some text
result1 = parse_ocr_text_for_levels('22274.0')
print('Result for \'22274.0\':', result1)

result2 = parse_ocr_text_for_levels('4123.5')
print('Result for \'4123.5\':', result2)

# Test with the problematic case
result3 = parse_ocr_text_for_levels('222743')
print('Result for \'222743\':', result3)

# Test mixed content
result4 = parse_ocr_text_for_levels('Mixed: 22274.0 and 4123.5')
print('Result for mixed content:', result4)

print('All tests completed successfully!')