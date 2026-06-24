# Fixes Applied

## 1) Backend group matching fix
File: `packages/analysis-service/services/analysis_service.py`

- Added tolerant group matching helpers.
- Handles frontend labels such as:
  - `1D MAX/MIN`
  - `CALL/PUT RESISTANCE/SUPPORT`
  - `BLIND SPOTS`
  - `ALL-GEX 3&4`
  - `GEX 1`, `GEX 2`, etc.
- Matches these against database groups such as:
  - `nq 1d max`
  - `es 1d min`
  - `nq call resistance`
  - `es put support`
  - `nq gex 3`
- Uses strict number boundaries so `gex 1` does not accidentally match `gex 10`.
- Applies the same tolerant matching to both included and excluded groups.

## 2) Auto-merge exclusion leak fix
File: `packages/analysis-service/services/analysis_service.py`

- Excluded groups are now removed before the auto-merge all-levels copy is made.
- This prevents disabled groups such as `GEX 3/4` from leaking into merged zones.

## 3) Startup reliability fix
File: `start_both.bat`

- Starts backend using the known-good `venv` launcher: `_start_backend.py`.
- Waits for `http://127.0.0.1:8000/health` to return OK before starting React.
- Starts React on port `3001`.

## 4) BL OCR_ERROR quick fix
File: `packages/analysis-service/services/image_service.py`

- Maps `BL OCR_ERROR` / `BL OCR ERROR` to `BL 7`, matching the documented `BL /` OCR problem.

## 5) NQ/ES value range mismatch fix (CRITICAL)
File: `packages/analysis-service/services/image_service.py`

**Root cause**: When the OCR detected "NQ" from an image header but the OCR-truncated value was in ES range (e.g., 7424 instead of 17424), the validation checked the value against the FILENAME only. Since filenames are timestamps (no ticker), it fell through to "value matches ANY range" → passed because 7424 IS valid ES range.

**Fix**: Validation now checks the value against the **detected ticker's** range. If a level labeled "NQ" has value 7424 (outside NQ range 15000-35000), it gets REJECTED as OCR truncation. This applies to both code paths (cell-by-cell OCR and `parse_ocr_data_for_levels`).

## Validation done

- Python compile check passed for:
  - `main.py`
  - `analysis_service.py`
  - `image_service.py`
  - `grouping_service.py`
  - `_start_backend.py`
- Ran mock group-matching checks for 1D, call/put, GEX, GEX 10 boundary, blind spots, and 0DTE.
