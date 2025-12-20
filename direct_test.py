import sys
    2 import os
    3 sys.path.append('D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\analysis-service')
    4 
    5 from services.image_service import parse_ocr_text_for_levels
    6 
    7 print('Testing the OCR parsing function directly...')
    8 
    9 # Test with some text
   10 result1 = parse_ocr_text_for_levels('22274.0')
   11 print('Result for \'22274.0\':', result1)
   12 
   13 result2 = parse_ocr_text_for_levels('4123.5')
   14 print('Result for \'4123.5\':', result2)
   15 
   16 # Test with the problematic case
   17 result3 = parse_ocr_text_for_levels('222743')
   18 print('Result for \'222743\':', result3)
   19 
   20 # Test mixed content
   21 result4 = parse_ocr_text_for_levels('Mixed: 22274.0 and 4123.5')
   22 print('Result for mixed content:', result4)
   23 
   24 print('All tests completed successfully!')