# PROJECT CONTINUATION DOCUMENT
## Session 1 — 09 July 2026

### 1. PROJECT IDENTITY

- **Project Name:** Firebase Image Levels Analyzer (misnomer — no Firebase used)
- **What This Project Is:** A local desktop tool that OCR-extracts trading price levels from screenshot images (gamma, GEX, BL, Call/Put, etc.), stores them in SQLite, groups nearby levels into zones, and presents analysis in a React/Electron UI.
- **Primary Objective:** Accurately extract 100% of price levels from dark-background trading screenshots with zero manual correction, classify them by ticker (NQ/ES/SPX/QQQ/SPY), and provide zone-based analysis.
- **Strategic Intent:** Replace manual screenshot-reading of trading levels with automated OCR, enabling faster and more reliable level tracking for day-trading decisions.
- **Hard Constraints:**
  - Must remain 100% local/offline (no cloud, no Firebase, no API keys for core function)
  - Python 3.11 venv at `my_python_3_11_env` — do not change Python version
  - Tesseract OCR is the only OCR engine that works (EasyOCR/PaddleOCR/DocTR/Mistral/DeepSeek all failed per `24-TOOLS USED.md`)
  - `start_both.bat` is the canonical launcher — backend on port 8000, frontend on port 3001
  - SQLite only (no external DB)
  - The actual app is in `packages/` — root-level `.py` scripts are debug scratch

### 2. WHAT EXISTS RIGHT NOW

- **What is built and working:**
  - FastAPI backend with full API: upload, OCR, grouping, analysis, templates, health check
  - React 19 + Electron frontend: upload UI, ticker tabs (ALL/ES/NQ/SPX/QQQ/SPY), algorithm dropdown, zone-threshold slider, template save/load, advanced filtering
  - Cell-by-cell OCR pipeline achieving ~115/115 levels on test images (per changelog)
  - SQLite persistence with date-based level storage
  - Zone grouping and analysis (auto-merge, standard, selected-only algorithms)
  - 32/33 backend tests passing, 20 frontend tests passing (per `4-THINGS TO DO.md`)

- **What is partially built:**
  - Ticker classification for SPX/QQQ/SPY — was partially working via OCR bracket detection but VALID_RANGES didn't include them (now fixed this session)
  - Analysis logic has known bugs: overlapping 1D Min/Max zones, scalping zone miscalculations, confluence calculation errors (per `10-CONTEXT.md`)

- **What is broken or blocked:**
  - **OCR value truncation on first row**: `~26271.19` OCR'd as `~262/1.19` → parsed as `262.0` → rejected as "garbage < 1000". The `7` digit is misread as `/` by Tesseract, and the `~` prefix combines with the slash to produce an unparseable number. **FIXED this session** with `fix_ocr_value()` function.
  - **BL 7 always becomes "BL OCR_ERROR"**: The digit `7` misread as `/` in level names like `BL 7` → `BL /` → `BL OCR_ERROR`. **FIXED this session** — `fix_partial_level_names()` now handles sub-character replacement and `BL5` no-space form.
  - **SPX/QQQ values misclassified as NQ**: 5-digit values ~25000-26000 from "Calculated From (SPX)" and "Calculated From (QQQ)" images were assigned ticker "NQ" because they fell in NQ's VALID_RANGES. **FIXED this session** — added SPX/QQQ/SPY to VALID_RANGES and updated `determine_ticker_by_format()`.
  - Value precision loss: `25892.06` → `25892.0` (decimal digits after `/` artifact like `25816./6` were lost). **FIXED this session** — `fix_ocr_value()` handles `/` in decimal portion.

- **What has NOT been started yet:**
  - E2E tests
  - Deployment packaging
  - Fixing analysis-logic bugs (overlapping zones, confluence errors) — separate from OCR bugs

### 3. ARCHITECTURE & TECHNICAL MAP

- **Tech stack / tools / platforms:**
  - Backend: Python 3.11, FastAPI 0.116.1, uvicorn, pytesseract 0.3.10, OpenCV 4.12, NumPy 2.2, Pillow, pandas, SQLite
  - Frontend: React 19.1, react-scripts 5 (CRA), Electron 37, React Testing Library
  - OCR: Tesseract (external binary, must be installed on system)
  - No Docker, no CI/CD, no cloud services

- **Key data structures, tables, files, or repos:**
  - `packages/analysis-service/analysis.db` — SQLite database (levels table with date, name, ticker, group, value columns)
  - `packages/analysis-service/services/image_service.py` — 60KB, the core OCR pipeline
  - `packages/analysis-service/services/analysis_service.py` — 43KB, grouping and analysis
  - `packages/analysis-service/services/grouping_service.py` — zone clustering
  - `packages/analysis-service/services/database_service.py` — SQLite CRUD
  - `packages/ui-app/src/App.js` — 1509 lines, the main React component
  - `search_scenario_templates.json` — saved analysis templates

- **How the system works end-to-end:**
  1. User uploads PNG images via React UI (POST /api/upload with date + files)
  2. Backend receives files, clears existing levels for that date from SQLite
  3. Each image is processed through `extract_levels_from_image()`:
     - Convert bytes → OpenCV image → grayscale
     - If dark background (mean < 128), invert image
     - Scale up 2x for better OCR
     - Apply Otsu threshold + dilation
     - Full OCR pass on grayscale to detect ticker brackets like `(SPX)`, `(NQ)`, `(ESH2026)`
     - Cell-by-cell OCR on thresholded image to extract level names (left column) and values (right column)
     - Fix OCR artifacts (tilde prefixes, slash→7, dash artifacts, duplicate leading digits)
     - Assign ticker to each level based on Y-position relative to detected brackets
     - Validate values against VALID_RANGES per ticker
  4. Levels saved to SQLite
  5. User triggers grouping (POST /api/grouping/{date}) → zones created by proximity threshold
  6. User triggers analysis (POST /api/analyze) → tier classification, zone summaries
  7. Results displayed in React UI with ticker tabs, zone filtering, template support

- **Naming conventions or standards in use:**
  - Level names: `BL N` (Blind Spot), `Gamma Wall 0DTE`, `HVL 0DTE`, `Call Resistance 0DTE`, `Put Support 0DTE`, `1D Max`, `1D Min`, `GEX 1`–`GEX 4`
  - Tickers: NQ, ES, YM, SPX, QQQ, SPY
  - Groups: `uncategorized` (default), then zone-based group names
  - Dates: ISO format `YYYY-MM-DD`

- **External dependencies:**
  - Tesseract OCR binary must be installed on Windows (typically at `C:\Program Files\Tesseract-OCR\tesseract.exe`)
  - No other external APIs or services

### 4. RECENT WORK — WHAT JUST HAPPENED (HIGH PRIORITY)

- **What was worked on in this session:**
  1. **Diagnosed and fixed trading daemons supervisor** (separate project at `D:\MyPythonProjects_2\trading-daemons\`):
     - The `TradingAutomationSupervisor` Windows scheduled task was missing, causing the supervisor to stop on July 6th and never restart
     - All 5 daemons (TV Sets Paster, Gamma Scraper, Zero Gamma Scraper, RegimeBot Screenshot, TV Connect Watcher) were dead
     - Cleaned stale PID lock files, created Startup folder shortcut, launched supervisor manually — all daemons now running
     - The supervisor config points to daemon scripts in `D:\MyPythonProjects_2\GEXBOT\` (not `trading-daemons\`)
  2. **Fixed 3 OCR bugs in `image_service.py`**:
     - Added `fix_ocr_value()` function to handle `~262/1.19` → `26271.19` (tilde prefix + 7→/ slash artifact)
     - Added `_try_fix_slash_artifacts()` helper for systematic slash replacement
     - Fixed `fix_partial_level_names()` to properly handle `BL /` → `BL 7` and `BL5` → `BL 5` (no-space form)
     - Added SPX, QQQ, SPY to `VALID_RANGES` with correct value ranges for "Calculated From" images
     - Updated `determine_ticker_by_format()` to prefer OCR-detected ticker and handle SPX in 25000-27000 range

- **What decisions were made and WHY:**
  - SPX "Calculated From" values are in the ~25000-27000 range (not 2500-8000 like actual SPX index prices). This is because the "Calculated From" column shows derived NQ-scale values, not the raw SPX index. Set SPX VALID_RANGES to (25000, 27000) accordingly.
  - The slash artifact (`/` for `7`) is the single most common OCR error on these dark-background images. Rather than patching individual cases, created a systematic `fix_ocr_value()` that strips prefixes, detects slash patterns, and tries `/→7` replacement with validation.
  - Chose to add `fix_ocr_value()` as a standalone function rather than inline in the cell-by-cell loop to keep the logic testable and the main loop readable.
  - Did NOT change the OCR preprocessing pipeline (scale factor, threshold method, dilation) — these are tuned and working for the test images.

- **What changed in the system:**
  - `packages/analysis-service/services/image_service.py`: ~200 lines changed
    - New function `fix_ocr_value()` (~60 lines) replaces the old inline slash-fix block (~80 lines)
    - New function `_try_fix_slash_artifacts()` (~30 lines) handles systematic slash→7 conversion
    - `VALID_RANGES` expanded from 3 entries (NQ/ES/YM) to 6 (added SPX/QQQ/SPY)
    - `determine_ticker_by_format()` updated for SPX 25000-27000 range
    - `fix_partial_level_names()` updated to handle no-space `BL5` form and sub-character replacement
  - `D:\MyPythonProjects_2\trading-daemons\`: stale PID files removed, startup shortcut created, supervisor relaunched

- **What was discussed but NOT yet implemented:**
  - The `schtasks` scheduled task for the supervisor needs admin elevation (UAC) — user declined the UAC prompt. A Startup folder shortcut was created instead. The user should run `install_supervisor_task.bat` as admin for a more robust solution.
  - Fixing analysis-logic bugs (overlapping zones, confluence errors from `10-CONTEXT.md`) — not started, separate from OCR bugs
  - The `trading-daemons\trading_supervisor_config.json` (root-level) only has 2 daemons, but `supervisor\trading_supervisor_config.json` has all 5 — the root-level one is stale/unused

- **Open threads or unresolved questions:**
  - Are the SPX/QQQ VALID_RANGES values (25000-27000) correct for all time? These are "Calculated From" values that scale with NQ prices. If NQ moves significantly, these ranges may need adjustment.
  - The analysis logic bugs (overlapping 1D Min/Max zones, scalping zone calculations, confluence errors) documented in `10-CONTEXT.md` are still unfixed.
  - The `determine_ticker_by_format()` fallback still defaults to `NQ` for ambiguous 5-digit values, which could be wrong if new ticker types are added.

### 5. WHAT COULD GO WRONG

- **Known bugs or issues:**
  - Analysis logic produces incorrect results for some inputs (overlapping zones, confluence errors) — see `10-CONTEXT.md`
  - Tesseract must be installed externally; if missing, OCR silently fails with no user-facing error
  - The `ui-app/` root directory is a stale duplicate of `packages/ui-app/` with no `src/` — editing it does nothing
  - `START_BACKEND.bat` and `START_BACKEND_COMPLETE.bat` reference a different venv (`../../venv`) than the working one (`my_python_3_11_env`)
  - Docs (`architecture.md`, `prd.md`) describe Flask+Vue, not the actual FastAPI+React stack

- **Edge cases to watch for:**
  - Images with light backgrounds (mean >= 128) skip inversion — if the user uploads a light-theme screenshot, the OCR pipeline branches differently and may not extract levels correctly
  - The `BL5` (no-space) form may appear with other digits too (`BL3`, `BL7`) — the fix handles this now but test coverage is thin
  - The `fix_ocr_value()` brute-force fallback (replace all `/` with `7`) could produce wrong numbers if the slash is actually a fraction separator, but this is extremely unlikely for 4-5 digit trading values
  - Multiple analysis.db files have historically appeared in different directories — if the wrong one is accessed, stale data appears

- **Technical debt or shortcuts taken:**
  - `image_service.py` is 60KB / ~1300 lines — it should be split into modules (OCR, validation, naming, grouping) but hasn't been because it works and refactoring risk is high
  - `App.js` is 1509 lines — same issue, should be split into components
  - No version pinning in requirements.txt (just `Pillow`, `pandas` without versions)
  - ~40 root-level numbered `.md` context files are session scratch, not documentation — they accumulate and clutter the repo
  - Several context files (22-, 21-, 16-) reference completely different projects

- **Assumptions being made that could be wrong:**
  - Assuming SPX "Calculated From" values will stay in 25000-27000 range — they scale with market prices
  - Assuming Tesseract `--oem 3 --psm 7` is the best config for all image types — no benchmarking done
  - Assuming the TradingView screenshot format (dark background, two-column table with `BL N` level names) won't change — if the source changes the format, OCR will break

### 6. HOW TO THINK ABOUT THIS PROJECT

1. **What is the core architectural pattern or design philosophy, and why was it chosen?**
   Cell-by-cell OCR on a preprocessed (inverted + thresholded) image, with a separate grayscale pass for ticker detection. This was chosen because full-image OCR on dark-background images was unreliable (bracket text like `(SPX)` gets destroyed by thresholding), while cell-by-cell on the thresholded image with row/column detection is highly accurate for numeric values. The two-pass approach (grayscale for structure, thresholded for values) is the key insight.

2. **What is the most common mistake a new person working on this would make?**
   Editing the threshold/scale/dilation parameters in the OCR pipeline thinking they can improve accuracy, when these values were hard-tuned through extensive trial-and-error (documented in `24-TOOLS USED.md`). Changing them will likely break extraction on existing test images. Also: editing files in the root `ui-app/` directory instead of `packages/ui-app/`.

3. **What looks like it should be refactored or redesigned but intentionally should NOT be? Why?**
   The 60KB `image_service.py` monolith. It should be split, but the OCR pipeline is fragile and tightly coupled — the preprocessing, threshold, scale, and OCR config are all interdependent. Splitting risks breaking the 100% detection rate. Leave it alone unless there's a clear, testable reason to change it.

### 7. DO NOT TOUCH LIST

- Do NOT refactor stable, working systems without being asked.
- Do NOT redesign architecture unless explicitly instructed.
- Preserve existing naming conventions (BL N, GEX N, ticker names).
- Maintain previously chosen tradeoffs — they were chosen for reasons documented above.
- Ask before introducing new frameworks, libraries, or dependencies.
- Do NOT change OCR preprocessing parameters (scale_factor=2, Otsu threshold, dilation kernel) without testing against all 10 test images.
- Do NOT use the root `ui-app/` directory — the real frontend is in `packages/ui-app/`.
- Do NOT use `START_BACKEND.bat` or `START_BACKEND_COMPLETE.bat` — use `start_both.bat`.
- Do NOT add Firebase or cloud dependencies — this project is intentionally local-only.
- Do NOT trust `docs_new/architecture.md` or `docs_new/prd.md` — they describe Flask+Vue, not the actual stack.
- Do NOT edit the `.bmad-core/`, `.iflow/`, `.claude/`, `.gemini/`, `.qwen/`, `.clinerules` directories.
- Do NOT delete the numbered `.md` context files — the owner uses them for session continuity.

### 8. CONFIDENCE & FRESHNESS

| Section | Confidence | Notes |
|---------|-----------|-------|
| 1. Project Identity | ✅ HIGH | Verified from code and docs |
| 2. What Exists Right Now | ✅ HIGH | Verified by running processes, reading code, checking git diff |
| 3. Architecture & Tech Map | ✅ HIGH | Read all key source files directly |
| 4. Recent Work | ✅ HIGH | I made these changes this session |
| 5. What Could Go Wrong | ⚠️ MEDIUM | Analysis bugs reported in `10-CONTEXT.md` not personally verified |
| 6. How to Think About This | ✅ HIGH | Based on direct code reading and OCR artifact analysis |
| 7. Do Not Touch List | ✅ HIGH | Preserved from existing instructions + session experience |
