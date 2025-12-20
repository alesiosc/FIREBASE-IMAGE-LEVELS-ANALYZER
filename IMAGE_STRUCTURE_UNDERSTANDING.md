# 📋 CRITICAL: IMAGE STRUCTURE UNDERSTANDING

## ⚠️ CORRECT UNDERSTANDING (DO NOT FORGET) - UPDATED

### ✅ CORRECT UNDERSTANDING - FINAL (User Confirmed)

**YOU UPLOAD 10 IMAGES TOTAL:**
- **2 images per ticker** (blind spots image + gamma levels image)
- **5 tickers** (NQ, ES, SPX, QQQ, SPY)
- **Total:** 5 tickers × 2 images = 10 images

### Structure of Each Image:

#### Blind Spots Image (per ticker):
- **Header row:** Column labels (e.g., "Level", "Value")
- **10 data rows:** BL 1, BL 2, BL 3, ... BL 10
- **2 columns:** Level name + Price value
- **Total rows:** 11 (1 header + 10 data)

#### Gamma Levels Image (per ticker):
- **Header row:** Column labels (e.g., "Level", "Value")  
- **13 data rows with DIFFERENT names:**
  - GEX 1, GEX 2, GEX 3, GEX 4 (only 4 GEX labels)
  - Then OTHER level names (e.g., "Gamma Wall", "1D Max", "1D Min", "Put Support", etc.)
  - NOT all named "GEX"
- **2 columns:** Level name + Price value
- **Total rows:** 14 (1 header + 13 data)

### Example for NQ:
1. **NQ Blind Spots image:**
   ```
   Level    | Value
   ---------|----------
   BL 1     | 22274.0
   BL 2     | 22250.5
   BL 3     | 22230.0
   ...
   BL 10    | 21950.0
   ```
   
2. **NQ Gamma Levels image:**
   ```
   Level          | Value
   ---------------|----------
   GEX 1          | 22300.0
   GEX 2          | 22275.0
   GEX 3          | 22250.0
   GEX 4          | 22225.0
   Gamma Wall     | 22200.0
   1D Max         | 22180.0
   1D Min         | 22100.0
   Put Support    | 22050.0
   ... (other names for remaining 5 levels)
   ```
   **(13 rows total, but only 4 are named "GEX")**

### Same Pattern for All Tickers:
- ES: 2 images (blind spots + gamma)
- SPX: 2 images (blind spots + gamma)
- QQQ: 2 images (blind spots + gamma)
- SPY: 2 images (blind spots + gamma)

### Total Expected Levels:
- **Per ticker:** 10 (blind spots) + 13 (gamma) = 23 levels
- **5 tickers:** 23 × 5 = 115 levels total
- **From 10 images:** Each image contains either 10 or 13 levels

### Why OCR is Failing:

**Current Issue:**
- **Detecting:** 91 levels (79%)
- **Missing:** 24 levels (21%)
- **Problem:** Primarily missing gamma levels
  - Specifically: Missing GEX 1-4 labels from gamma images
  - Also missing other gamma level names ("Gamma Wall", "1D Max", etc.)

**Root Cause:**
Each image is a **simple 2-column table**:
- Column 1: Level name (e.g., "BL 1", "GEX 1")
- Column 2: Price value (e.g., "22274.0")

But Tesseract is:
1. Not detecting the "GEX" text in gamma images
2. Possibly reading rows incorrectly
3. Creating duplicates from reading same data multiple times

### Correct OCR Approach for 2-Column Tables:

**For each uploaded image:**
1. **Detect 2 columns** (level name + value)
2. **Detect rows** (including header)
3. **OCR each cell separately:**
   - Left column cells: Extract level names (BL 1-10 or GEX 1-13)
   - Right column cells: Extract price values
4. **Pair them up:** Each row = one level

**Why this will work:**
- Simple 2-column structure (not complex multi-ticker layout)
- Can OCR each cell individually with high scaling
- Header row can be skipped or used for validation
- Should detect ALL levels including GEX labels

---

## 🎯 CORRECTED APPROACH

### Step 1: Detect Ticker Sections (Horizontal Separators)
- Find large white space gaps between ticker sections
- Should find 4 separators → 5 sections

### Step 2: For Each Ticker Section
- Detect ticker name/label at top
- Find 2 table regions (blind spots + gamma)
- Detect row separators within each table

### Step 3: OCR Each Row/Cell
- Process each level separately
- Better detection of small labels like "GEX 1"

---

**REMEMBER THIS:** 
- 1 image
- 5 ticker sections (vertical stack)
- 2 tables per section
- 23 levels per ticker
- Total: 115 levels
