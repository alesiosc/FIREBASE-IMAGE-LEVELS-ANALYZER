import sys
sys.path.append('D:\\MyPythonProjects_2\\FIREBASE_IMAGE_LEVELS_ANALYZER\\packages\\analysis-service')

from services.image_service import parse_ocr_text_for_levels

# Test the function with sample OCR text that might contain the value '222743'
test_texts = [
    "222743",
    "2227.43",
    "The level is 2227.43 today",
    "1234.56 222743 4567.89",
    "Some text with numbers: 123, 456, 789.01, 222743"
]

print("Testing the updated parse_ocr_text_for_levels function:")
print("="*50)

for i, text in enumerate(test_texts, 1):
    print(f"Test {i}: Input text = '{text}'")
    result = parse_ocr_text_for_levels(text)
    print(f"Output: {result}")
    print("-" * 30)

# Test with empty text
print(f"Test {len(test_texts)+1}: Input text = '' (empty)")
result = parse_ocr_text_for_levels('')
print(f"Output: {result}")
print("-" * 30)