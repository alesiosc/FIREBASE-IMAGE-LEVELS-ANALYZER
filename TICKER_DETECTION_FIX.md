# Ticker Detection Fix - 2025-12-02

## Problem
- All 114 levels detected, but with incorrect ticker distribution
- **SPX missing all 10 Blind Spot levels** (only showing 13 instead of 23)
- Actual: ES:29, NQ:26, QQQ:23, SPX:13, SPY:23 = 114 total
- Expected: ES:23, NQ:23, QQQ:23, SPX:23, SPY:23 = 115 total
- Root cause: **SPX and ES both have 4-digit values**, so SPX levels were being assigned to ES

## Solution Applied
Modified `packages/analysis-service/services/image_service.py`:

### What Changed
1. **Added full OCR pass before cell processing** (line 160-166)
   - Runs `pytesseract.image_to_data()` on the preprocessed image
   - Extracts bracketed ticker markers like `(NQZ2025)`, `(ESZ2025)`, etc.
   - Uses existing `extract_ticker_from_ocr()` function

2. **Enhanced ticker assignment logic** (lines 203-240)
   - Calculates vertical center position of each data row
   - Finds which ticker section the row belongs to based on Y position
   - If row is BEFORE first bracketed ticker → uses digit-count fallback
   - If row is BETWEEN two tickers → assigns to the ticker above it
   - If row is AFTER last ticker → assigns to the last ticker

3. **Added ticker count logging** (lines 255-263)
   - Logs breakdown of levels per ticker after extraction
   - Makes debugging easier

### How It Works
For images with multiple ticker sections:
```
Header Row
-----------
Level 1: 6123.45    ← Before any ticker → ES (4-digit fallback)
Level 2: 6145.78    ← Before any ticker → ES (4-digit fallback)

(NQZ2025)           ← First ticker marker at Y=300
-----------
Level 3: 21234.50   ← After NQ, before next → NQ
Level 4: 21456.75   ← After NQ, before next → NQ

(SPXZ2025)          ← Second ticker marker at Y=600
-----------
Level 5: 5678.90    ← After SPX, before next → SPX
```

### Fallback Logic (ENHANCED)
If no bracketed tickers found in OCR:
- **5-digit number** (e.g., 21234.50) → NQ
- **4-digit number** (e.g., 6123.45) → ES or SPX:
  - Check filename first ("spx" → SPX, "es" → ES)
  - If no filename hint: value >= 6100 → SPX, value < 6100 → ES
- **3-digit number** (e.g., 456.78) → SPY/QQQ/SPX (checks filename)

## Key Insight from Testing
Images show that **Blind Spot values are 5-digit for ALL tickers** (~24000-26000):
- NQ Blind Spots: 24515-25397 (5 digits, NO bracket)
- ES Blind Spots: 24518-25553 (5 digits, `(ESZ2025)` in header)
- SPX Blind Spots: 24535-25571 (5 digits, `(SPX)` in header)

**This means digit-count fallback CANNOT work for Blind Spots!**

The ONLY reliable method is extracting the bracketed ticker from the header:
- `"Key Levels Calcultated From (ESZ2025)"` → ES
- `"Key Levels Calcultated From (SPX)"` → SPX
- No bracket → Uses filename fallback (but uploads have timestamp names!)

## Final Fixes Applied
1. **Enhanced bracketed ticker extraction** - now combines nearby text on same line
2. **Prioritized filename checking** in fallback (before digit-count)
3. **Added warning logging** for 5-digit Blind Spot values without ticker info

## Expected Result
After restarting backend and re-uploading images:
- ✅ All 115 levels detected (not 114)
- ✅ Properly distributed: ES:23, NQ:23, SPX:23, QQQ:23, SPY:23
- ✅ Ticker tabs show correct counts
- ✅ Each level assigned to correct ticker based on bracketed header

## Testing Steps

**IMPORTANT:** The current database has images uploaded on 2025-12-03, but the test_images folder contains different images from 2025-10-03. You need to re-upload the correct images!

1. **Clear database**
   ```powershell
   Remove-Item packages\analysis-service\analysis.db
   ```

2. **Restart backend**
   ```powershell
   .\packages\analysis-service\START_BACKEND.bat
   ```

3. **Upload ALL 10 images from test_images folder via UI**
   - Located in: `packages/analysis-service/test_images/`
   - 10 images total:
     - 2025-10-03_125021.png (NQ Blind Spots - NO bracket)
     - 2025-10-03_125034.png (ES Blind Spots - has ESZ2025)
     - 2025-10-03_125047.png (SPX Blind Spots - has SPX)
     - 2025-10-03_125102.png (QQQ Blind Spots - has QQQ)
     - 2025-10-03_125114.png (SPY Blind Spots - has SPY)
     - 2025-10-03_125616.png (NQ Gamma - NO bracket)
     - 2025-10-03_125645.png (SPY Gamma - has SPY)
     - 2025-10-03_125709.png (QQQ Gamma - has QQQ)
     - 2025-10-03_125738.png (SPX Gamma - has SPX)
     - 2025-10-03_125802.png (ES Gamma - has ESZ2025)

4. **Check results:**
   - Total: 115 levels (not 114)
   - ES: 23 levels (not 11)
   - NQ: 23 levels (not 26)  
   - SPX: 23 levels (not 31)
   - QQQ: 23 levels ✅
   - SPY: 23 levels ✅

5. **Verify no cross-ticker contamination:**
   - Each image should contribute levels to ONLY ONE ticker
   - No image should have levels split between multiple tickers

## Code Quality
- Uses existing functions (no duplication)
- Maintains same preprocessing pipeline
- Adds detailed logging for debugging
- Fallback logic preserved for edge cases
