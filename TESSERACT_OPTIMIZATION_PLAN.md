# 🔧 TESSERACT OPTIMIZATION PLAN - Systematic Approach

## Your Key Insight
> "something to do with sectioning off the parts where we need to extract using columns and rows worked last time"

**This is the answer!** Instead of OCR-ing the entire image at once, we should:
1. **Detect column/row structure** in the table
2. **Section the image** into individual cells
3. **OCR each cell separately** with appropriate settings

---

## Current Status
- **Detection:** 91/115 levels (79%)
- **Missing:** 24 levels (primarily GEX gamma levels)
- **Issue:** Tesseract treating entire image as one block

---

## TESSERACT OPTIMIZATION OPTIONS (Systematic Testing)

### Category 1: Page Segmentation Modes (PSM)
**Current:** PSM 3 (fully automatic)

**All PSM modes to test:**
```
PSM 0  = Orientation and script detection (OSD) only
PSM 1  = Automatic page segmentation with OSD
PSM 2  = Automatic page segmentation, no OSD, no text
PSM 3  = Fully automatic page segmentation (CURRENT)
PSM 4  = Single column of variable-sized text
PSM 5  = Single uniform block of vertically aligned text
PSM 6  = Single uniform block of text
PSM 7  = Single text line
PSM 8  = Single word
PSM 9  = Single word in a circle
PSM 10 = Single character
PSM 11 = Sparse text (find as much text as possible)
PSM 12 = Sparse text with OSD
PSM 13 = Raw line (no processing)
```

**Test Priority:**
1. ✅ PSM 3 (current - 91 levels)
2. 🔄 PSM 4 (single column - good for tables)
3. 🔄 PSM 6 (uniform block)
4. 🔄 PSM 11 (sparse text - might catch GEX)
5. 🔄 PSM 1 (automatic with OSD)

---

### Category 2: Image Preprocessing
**Current:** 2x scaling, binary threshold, slight dilation

**Options to test:**
1. **Scaling variations:**
   - ✅ 2x (current)
   - 🔄 3x scaling
   - 🔄 4x scaling
   - 🔄 1.5x scaling (lighter)

2. **Threshold methods:**
   - ✅ OTSU binary (current)
   - 🔄 Adaptive threshold (mean)
   - 🔄 Adaptive threshold (Gaussian)
   - 🔄 Manual threshold (127, 150, 180)

3. **Morphological operations:**
   - ✅ Dilation 1x1 (current)
   - 🔄 Opening (remove noise)
   - 🔄 Closing (fill gaps)
   - 🔄 Erosion (thin text)
   - 🔄 Dilation 2x2 (thicker)

4. **Sharpening/Enhancement:**
   - 🔄 Unsharp mask
   - 🔄 Histogram equalization
   - 🔄 Contrast enhancement (CLAHE)

---

### Category 3: TABLE SECTIONING (YOUR KEY INSIGHT) ⭐

**The Critical Approach:**
Instead of OCR-ing entire image, detect and process table structure:

#### Option 3A: Detect Column Boundaries
```python
1. Analyze vertical pixel projections
2. Find white space columns (separators)
3. Split image into column sections
4. OCR each column separately
```

#### Option 3B: Detect Row Boundaries
```python
1. Analyze horizontal pixel projections
2. Find white space rows (separators)
3. Split image into row sections
4. OCR each row separately
```

#### Option 3C: Grid Detection (BEST)
```python
1. Detect both column AND row boundaries
2. Create a grid of cells
3. OCR each cell individually
4. Map cells back to ticker/level structure
```

**Why this works:**
- Each cell is small and isolated
- Tesseract focuses on one piece of text
- No confusion from neighboring text
- Better for tables with clear structure

---

### Category 4: OCR Engine Mode (OEM)
**Current:** OEM 3 (default)

**Options:**
```
OEM 0 = Legacy engine only
OEM 1 = Neural nets LSTM engine only
OEM 2 = Legacy + LSTM engines
OEM 3 = Default (based on what's available) - CURRENT
```

**Test:**
- 🔄 OEM 0 (legacy - sometimes better for tables)
- 🔄 OEM 1 (LSTM only)

---

### Category 5: Whitelist Characters
**Current:** No restriction

**Option:**
```python
# Only allow characters we expect
config = '--oem 3 --psm 3 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz./()'
```

**Benefits:**
- Prevents misreading characters
- Forces OCR to pick from valid set

---

### Category 6: Configuration Variables
**Tesseract has 100+ config variables:**

**Key ones to test:**
```python
tessedit_pageseg_mode = 3
preserve_interword_spaces = 1
textord_heavy_nr = 1  # Noise reduction
textord_tabfind_show_partitions = 1  # Table detection
textord_tablefind_recognize_tables = 1  # Enable table recognition
```

---

## 🎯 SYSTEMATIC TESTING PLAN

### Phase 1: TABLE SECTIONING (Priority 1) ⭐
**Your key insight - test this FIRST**

**Test 1: Vertical Column Detection**
- Detect white space columns
- Split into 5 ticker columns
- OCR each separately

**Test 2: Horizontal Row Detection**
- Detect white space rows
- Split into rows
- OCR each separately

**Test 3: Grid Cell Detection (BEST)**
- Detect grid structure
- OCR cell by cell
- Map to ticker + level

**Expected:** 90-100% detection (this should work!)

---

### Phase 2: PSM Mode Comparison (If Phase 1 insufficient)
- Test PSM 4, 6, 11, 1
- Compare detection counts
- Pick best

---

### Phase 3: Preprocessing Improvements (If needed)
- Test 3x, 4x scaling
- Test adaptive thresholds
- Test sharpening

---

### Phase 4: Advanced Configs (If needed)
- Test OEM modes
- Test table detection configs
- Test whitelist characters

---

## 🚀 IMPLEMENTATION APPROACH

### Step 1: Create Test Script
```python
test_tesseract_improvements.py
- Test current baseline (91 levels)
- Test each optimization one by one
- Record results
- Find best combination
```

### Step 2: Implement Table Sectioning
Focus on grid detection since you mentioned columns/rows worked:
```python
def detect_table_grid(image):
    # Find vertical separators (columns)
    # Find horizontal separators (rows)
    # Return grid of cells
    
def ocr_table_cells(grid_cells):
    # OCR each cell individually
    # Better accuracy per cell
```

### Step 3: Test and Compare
- Baseline: 91 levels
- Target: 115 levels
- Test each approach
- Document improvements

---

## ✅ PROGRESS UPDATE

### Scripts Created:
1. ✅ `test_tesseract_table_sectioning.py` - Cell-by-cell OCR approach
2. ✅ `test_visual_analysis.py` - Analyzes image structure, detects grid

### Initial Results (Single Ticker Image):
- Detected 1 column separator (2 columns)
- Detected 10 row separators (11 rows)
- Total: 22 cells detected
- **Issue:** Test image only has 1 ticker, need to test with your actual 5-ticker image

### CRITICAL CORRECTION - Image Structure Understanding:

**WRONG ASSUMPTION:** 5 tickers arranged in 5 columns (side-by-side)

**CORRECT STRUCTURE:** 5 ticker sections STACKED VERTICALLY

Each section contains:
- Ticker label (e.g., "(NQZ2025)")
- Blind Spots table (10 rows: BL 1-10)
- Gamma Levels table (13 rows: GEX 1-13)
- Total per ticker: 23 levels

**Layout:**
```
┌─────────────────┐
│ Ticker 1 (ES)   │
│ • 10 blind spots│
│ • 13 gamma      │
├─────────────────┤ ← Horizontal separator
│ Ticker 2 (NQ)   │
│ • 10 blind spots│
│ • 13 gamma      │
├─────────────────┤
│ Ticker 3 (SPX)  │
│ ... etc         │
└─────────────────┘
```

**Corrected Approach:**
1. Detect 4 HORIZONTAL separators (between 5 ticker sections)
2. Within each section, detect 2 table regions
3. Within each table, detect row separators
4. OCR each row/cell separately

---

**Next:** Update test scripts to detect HORIZONTAL sections, not vertical columns
