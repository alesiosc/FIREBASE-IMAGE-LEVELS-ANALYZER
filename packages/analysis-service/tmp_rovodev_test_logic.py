"""Test if the new logic is in the code"""
import sys
sys.path.insert(0, '.')

from services.image_service import parse_ocr_data_for_levels
import inspect

# Get the source code of the function
source = inspect.getsource(parse_ocr_data_for_levels)

# Check if our new logic is there
if "BEFORE the first bracketed ticker" in source:
    print("✅ NEW LOGIC IS PRESENT in the code!")
    print("\nSearching for the specific fix...")
    if "first_ticker_y = tickers[0][1]" in source:
        print("✅ The fix for levels before first ticker IS in the code!")
    else:
        print("❌ The fix is NOT in the code!")
else:
    print("❌ NEW LOGIC IS NOT in the code - server might not have reloaded!")

# Check line count
lines = source.split('\n')
print(f"\nFunction has {len(lines)} lines")
print("\nLooking for the key section around ticker assignment...")
for i, line in enumerate(lines[100:150], start=100):
    if "first_ticker_y" in line or "BEFORE" in line:
        print(f"Line {i}: {line}")
