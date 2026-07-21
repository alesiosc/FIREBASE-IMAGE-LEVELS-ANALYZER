# PROJECT CONTINUATION DOCUMENT
## Session 2 — 18-Jul-2026

### 1. PROJECT IDENTITY

- **Project Name:** Firebase Image Levels Analyzer (working copy: `FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2`)
- **What This Project Is:** A tool that captures Gamma Levels EOD and Blindspots level data for futures/ETF tickers (ES, NQ, QQQ, SPX, SPY, YM, …) directly from the authenticated MenthorQ dashboard GUI (`dashboard.menthorq.io/en/levels`) via Chrome DevTools Protocol (CDP), then runs a local analysis pipeline (`group_levels` + `analyze_levels`) that groups levels into zones/tiers and reports confluence. The end goal is a trader-facing "levels sheet" (see `C:\Users\Cameron\Documents\new 1.txt`) listing per-ticker SETs (Gamma/Blindspots/Extremes/Scalping/Confluence).
- **Primary Objective:** Produce fresh, GUI-captured Gamma Levels EOD + Blindspots text blocks for the requested tickers and feed them through the analysis pipeline to generate the per-SET level sheet — WITHOUT modifying the existing pipeline/OCR code.
- **Strategic Intent:** Replace stale/API-derived level data with live, GUI-captured ground truth so the trader has current, accurate levels. The GUI capture path is the sanctioned source now that the API Bearer token is expired.
- **Hard Constraints:** Do NOT modify the pipeline (`grouping_service.py`, `analysis_service.py`) or OCR code. Capture-only + validate. Tickers must be selected through the GUI (no API). The "Select Tickers" / level-type pickers are the only sanctioned inputs.

### 2. WHAT EXISTS RIGHT NOW

- **What is built and working:**
  - ✅ CDP driver `_ui_repl.py` (JSON step list via stdin; supports `js`/`file`, `text`, `click`, `key`, `combo`, `nav`; env `PAGE_IDX` and `REPL_OUT`; writes UTF-8; fixes the old double-`result` nesting bug so `val()` returns real values).
  - ✅ A library of injected JS helpers in the project root (`js_*.js`): `js_sel_ensure5.js`, `js_sel_one.js`, `js_capture.js`, `js_setopt.js`, `js_open_ticker_combo.js`, `js_combo_inner.js`, `js_state_probe.js`, `js_clear_input.js`, etc.
  - ✅ `_extract_block.py` (parses a capture run's `repl_out.txt` and writes a `<pre>` block file), `_combine.py` (combines per-ticker captures into `gamma_block.txt`/`blind_block.txt`), `_place_in_new1.py` (inserts captured levels under the SET titles in `new 1.txt`), `_run_pipeline.py` (runs the analysis).
  - ✅ **The NQ-add blocker is RESOLVED.** Fresh, GUI-captured blocks exist for NQ and ES Gamma Levels EOD + Blindspots, combined and placed into `C:\Users\Cameron\Documents\new 1.txt`. `pipeline_out.txt` regenerated (NQ zones=6, ES zones=6).
- **What is partially built:**
  - ⚠️ The end-to-end "capture → combine → pipeline → place in sheet" flow works but is a sequence of manual helper scripts, not one orchestrated command. SET 2 and SET 5/6/7 (Extremes/Scalping/Confluence) in `new 1.txt` are NOT yet populated from the pipeline output (only SET 1 = Gamma and SET 4-BK = Blindspots were placed).
- **What is broken or blocked:**
  - ❌ None blocking. (The prior "NQ cannot be added" blocker is closed — see Recent Work.)
- **What has NOT been started yet:**
  - YMU2026 (YM) capture — deferred by user.
  - Populating SET 2 / SET 5/6/7 in `new 1.txt` from `pipeline_out.txt` (derived SETs).
  - Converting the Blindspots placement under SET 4-BK into the condensed/labeled format the template originally used (`30000-HvolC;29800-HvolP;…`) instead of the raw `$NQU2026: BL 1, …` format.
  - Writing a single orchestration script for the full capture→sheet flow.

### 3. ARCHITECTURE & TECHNICAL MAP

- **Tech stack / tools / platforms:**
  - Python 3 venv at `<project>\venv\Scripts\python.exe`.
  - `websocket-client` for CDP; `urllib` for `http://localhost:9230/json` target list.
  - Chrome launched with `--remote-debugging-port=9230` (user-scoped, already authenticated to MenthorQ). Node-free; all browser scripting is injected JS evaluated via `Runtime.evaluate` (returnByValue; `awaitPromise` supported).
- **Key data structures, tables, files, or repos:**
  - `backup_before_complete_levels_fix_20260711_200823\packages\analysis-service\services\analysis_service.py` → `analyze_levels()` — **ONLY** location; the active `services/` copy does NOT contain it. `grouping_service.py` (active) → `group_levels()`.
  - `menthorq_source.py` → API path (`fetch_gamma_levels`, etc.); relies on Bearer token in `head.txt` — **expired**, do not rely on it.
  - Capture artifacts in `C:\Users\Cameron\AppData\Local\Temp\opencode\`: `gamma_block.txt`, `blind_block.txt`, `pipeline_out.txt`, `repl_out.txt`, `nq_gamma.txt`, `nq_blind.txt`, `es_gamma.txt`, `es_blind.txt`, `pipeline_log.txt`.
  - Deliverable layout: `C:\Users\Cameron\Documents\new 1.txt` (titles: `NQ SET 1`, `NQ SET 2`, `NQ SET 4 - BK`, `NQ SET 5/6/7`, and same for ES, YM, GC, CL). Backup at `new 1.bak.txt`.
- **How the system works end-to-end:**
  1. Open `/en/levels` in the authed Chrome (CDP target idx 1 = `E6ED116AFE82187FD1AB729117C16741`; the *real* levels page). (idx 0 `E1A24A1A…` is a separate tab that drifts to `/en/chats` — ignore it.)
  2. Click the **Select Tickers** `role=combobox` → cmdk palette of ALL ~1393 tickers. Click the desired ticker(s) one-by-one; each click ACCUMULATES a badge (multi-select). ~700ms between clicks avoids React state races. Trigger **badges** are the source of truth (ignore the stale `data-state="checked"` on the first list item after reload).
  3. Set level type via the OTHER `role=combobox` (text "Gamma Levels EOD" / "Blindspots") → pick option → click **Search** → copy the `<pre>` block. The `<pre>` contains one `$SYM:` line per selected ticker.
  4. Combine per-ticker `<pre>` blocks, run `group_levels` + `analyze_levels` (ES/NQ/QQQ/SPX/SPY) → zones/tiers/confluence in `pipeline_out.txt`.
  5. Place raw Gamma under `SET 1` titles and raw Blindspots under `SET 4 - BK` titles in `new 1.txt`.
- **Naming conventions or standards in use:**
  - UI ticker labels use futures root + expiry (`ESU2026`, `NQU2026`); pipeline/levels use root (`ES`, `NQ`). `parse_block()` strips the `U\d{4}$` suffix.
  - Block line format: `Gamma  $SYM: Call Resistance,val,Put Support,val,HVL,val,1D Min,val,1D Max,val,Call Resistance 0DTE,val,Put Support 0DTE,val,HVL 0DTE,val,Gamma Wall 0DTE,val,GEX 1..10,vals` and `Blindspots  $SYM: BL 1,val … BL 10,val`.
- **External dependencies:**
  - MenthorQ dashboard (authenticated Chrome on 9230).
  - MenthorQ API — expired token; UI capture only.

### 4. RECENT WORK — WHAT JUST HAPPENED (HIGH PRIORITY)

- **What was worked on in this session:**
  - Closed the long-standing "NQ cannot be added" blocker and completed the full UI capture for NQ and ES (Gamma Levels EOD + Blindspots) as **separate GUI passes (NQ first, then ES)**, exactly as the user directed.
  - Fixed a false claim in the prior continuation doc (`AI_Continuation_Document-17-Jul-2026-1430.md`): "Select Tickers lists ONLY already-added tickers" is WRONG — it lists all ~1393; and the header Symbol-search result is a **navigator** (routes to `/en/chats`), not an add-ticker control.
  - Generated the combined blocks, re-ran the pipeline, and placed the captured levels into `new 1.txt`.
- **What decisions were made and WHY:**
  - **Select Tickers is a full multi-select cmdk picker (not "already-added only").** Verified by typing `NQU2026` → filtered to exactly `NQU2026`; clicking accumulates a badge. (Prior sessions wrongly concluded NQ was unaddable and that the header search must be used.)
  - **The header "Symbol search" result click is a navigator.** A JS `.click()` on the real `<BUTTON>` (center ~668,448, the only element with `onClick`) switches the active symbol to `NQU2026` but then navigates the page to `/en/chats`. Therefore NQ is added via the **Select Tickers palette**, never the header search.
  - **Each palette click accumulates; rapid clicks race React.** With ~700ms between clicks, badges stack correctly (NQ→QQQ→SPX→SPY confirmed). Without the wait, the `data-state="checked"` read shows only the last item (a transient artifact), which previously fooled us into thinking it was single-select.
  - **The `<pre>` reflects all selected tickers.** One capture with NQ+ES selected yields both `$NQU2026` and `$ESU2026` lines — so a single combined block covers both perspectives. But the user wanted them run **separately (NQ then ES)**, so we captured NQ-only and ES-only passes and combined NQ-then-ES.
  - **Pipeline scope this pass = NQ + ES only.** `gamma_block.txt`/`blind_block.txt` contain just NQ and ES; QQQ/SPX/SPY report "NO LEVELS" (expected). The pipeline loop still iterates all five.
- **What changed in the system:**
  - New/updated helpers: `_ui_repl.py` (fixed `val()` nesting), `js_sel_one.js`, `js_sel_ensure5.js`, `js_capture.js`, `js_setopt.js`, `_extract_block.py`, `_combine.py`, `_place_in_new1.py`.
  - `new 1.txt` now has fresh NQ + ES Gamma (under SET 1) and Blindspots (under SET 4-BK). Backup `new 1.bak.txt` created.
  - Prior continuation doc corrected in place (blocker marked RESOLVED; Select Tickers / Symbol-search claims fixed; "partially built / not started" updated).
- **What was discussed but NOT yet implemented:**
  - Populating SET 2 and SET 5/6/7 (Extremes/Scalping/Confluence) in `new 1.txt` from `pipeline_out.txt`.
  - Converting SET 4-BK placement to the condensed labeled format.
  - YMU2026 capture.
- **Open threads or unresolved questions:**
  - The condensed Blindspots format used originally in `new 1.txt` SET 4-BK (`30000-HvolC;29800-HvolP;30050-UpperPDVR;…`) is a TRANSFORM of the raw blindspot levels — we don't yet have that transformer; we placed the raw `$NQU2026: BL 1, …` instead. Confirm with user whether raw or condensed is wanted.
  - SET 1 title counts in `new 1.txt` (`NQ SET 1 (10)`, `ES SET 1 (2)`) are pre-existing/estimated; the raw gamma line count differs. Leave titles as-is unless told.

### 5. WHAT COULD GO WRONG

- **Known bugs or issues:**
  - PowerShell pipe corruption: chaining many `| sqz.exe compress --cmd …` stages mangles the command. Keep pipe chains short, or have Python write results to `repl_out.txt` and read that file.
  - `analyze_levels` is ONLY in the backup copy — if backups are "cleaned up", the pipeline breaks.
- **Edge cases to watch for:**
  - Two `ESU2026` spans and two `role=combobox` (Select Tickers vs level-type) — always scope selectors; the level-type combobox is the one whose text is "Gamma Levels EOD"/"Blindspots".
  - The ticker combobox trigger text changes from "Select Tickers" (empty) to the selected ticker(s) once badges exist — so `openSel` must match `/Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/`, not literally "Select Tickers".
  - Clicking a combobox TOGGLES its popover — if it's already open, a click closes it. Always assert the palette is closed (Escape) before opening in a fresh step.
  - Bearer token expiry — API path 404s; rely on UI capture.
- **Technical debt or shortcuts taken:**
  - The capture is a chain of manual helper scripts, not one orchestrator. Fine for now; consolidate later if asked.
  - `new 1.txt` SET 4-BK currently holds raw blindspot format, not the original condensed format.
- **Assumptions being made that could be wrong:**
  - That the separate NQ-then-ES passes are what the user wants for the final sheet (vs. a single all-tickers capture). The user explicitly confirmed separate passes this session.
  - That raw (not condensed) format under SET 4-BK is acceptable.

### 6. HOW TO THINK ABOUT THIS PROJECT

1. **Core architectural pattern:** Capture-from-UI is the sanctioned data source (API token expired). The pipeline is a pure function over text blocks — never edit it; feed it better blocks. The "sheet" (`new 1.txt`) is the human-facing output, laid out by SET titles that the captured levels plug into.
2. **Most common mistake a new person would make:** Trying to add NQ via the header "Symbol search" dialog (its result click NAVIGATES to `/en/chats`, it does NOT add a ticker). Also: assuming the Select Tickers palette lists only already-added tickers (it lists all ~1393); using CDP mouse clicks on the header chip (does nothing — use DOM `.click()`); or reading `data-state="checked"` as the selection source (use the trigger **badges**).
3. **What looks like it should be refactored but intentionally should NOT:** The pipeline (`grouping_service.py`/`analysis_service.py`) — it is the validated analysis and must stay untouched. The two separate `ESU2026` spans / two comboboxes look redundant but are real (header vs sidebar; tickers vs level-type) — disambiguate, don't "fix".

### 7. DO NOT TOUCH LIST

- Do NOT refactor or edit the analysis pipeline (`grouping_service.py`, `analysis_service.py`) or any OCR code.
- Do NOT "simplify" the dual `ESU2026` spans or the two `role=combobox` elements.
- Preserve existing naming conventions (`ESU2026`→ES mapping, `$SYM:` block format).
- Maintain the GUI-capture approach; do not reintroduce the expired API path as a data source.
- Do NOT delete `backup_before_complete_levels_fix_20260711_200823` (it holds the only `analyze_levels`).
- Ask before adding frameworks/libraries or changing the CDP/Python approach.

### 8. CONFIDENCE & FRESHNESS

- ✅ HIGH — CDP on 9230 live; idx 1 (`E6ED116A…`) is the real `/en/levels`; header chip `.click()` opens Symbol search (result = navigator to `/en/chats`); Select Tickers is a ~1393-ticker cmdk multi-select (typing `NQU2026` filters to it; clicking adds a badge); `<pre>` includes all selected tickers.
- ✅ HIGH — Verified this session: 4 separate captures (NQ gamma/blind, ES gamma/blind) produced correct `$NQU2026`/`$ESU2026` blocks; combined `gamma_block.txt` (655) + `blind_block.txt` (327); pipeline ran (NQ zones=6, ES zones=6); placed into `new 1.txt` (backup `new 1.bak.txt`).
- ⚠️ MEDIUM — The condensed Blindspots format originally in `new 1.txt` SET 4-BK is a transform we haven't reproduced; we placed raw format. Confirm with user.
- ❓ LOW — Whether SET 2 / SET 5/6/7 in `new 1.txt` should be auto-populated from `pipeline_out.txt` (user hasn't confirmed).

---

STEP 2: RESUME PROMPT (copy-pasteable, standalone)

```
Read the attached AI_Continuation_Document-18-Jul-2026-1339.md in full before doing anything.

Then check for a USER DIRECTIVE below.

Summarize your understanding of the current project state in 3-5 sentences, confirm the next action you will take, and only ask clarification questions if something blocks execution. Then begin working.

=== UNDERSTANDING (fill as the AI, then proceed) ===
This project captures Gamma Levels EOD + Blindspots level data for ES/NQ (and optionally QQQ/SPX/SPY/YM) from the authenticated MenthorQ dashboard GUI via CDP (port 9230, target idx 1 = E6ED116AFE82187FD1AB729117C16741), then runs the local analysis pipeline (group_levels + analyze_levels) to build the trader "levels sheet" (C:\Users\Cameron\Documents\new 1.txt). The long-standing NQ-add blocker is RESOLVED: the "Select Tickers" combobox is a full ~1393-ticker cmdk multi-select (click each ticker to accumulate a badge; ~700ms between clicks), and the header "Symbol search" result is a NAVIGATOR (routes to /en/chats), NOT an add control. This session already produced fresh NQ-then-ES captures, combined them into gamma_block.txt/blind_block.txt, re-ran the pipeline, and placed raw Gamma under SET 1 and raw Blindspots under SET 4-BK in new 1.txt (backup new 1.bak.txt). Do NOT modify the pipeline/OCR code.

=== NEXT ACTION ===
Confirm the open items with the user, then proceed: (a) decide raw vs condensed format for SET 4-BK Blindspots, and (b) optionally populate SET 2 and SET 5/6/7 (Extremes/Scalping/Confluence) in new 1.txt from pipeline_out.txt. No code changes to the pipeline unless explicitly authorized.

--- USER DIRECTIVE (fill in or leave blank):
[Open items from this session, awaiting user decision:
 1. SET 4-BK in new 1.txt currently holds the RAW blindspot format ($NQU2026: BL 1, …). The template originally used a condensed/labeled format (30000-HvolC;29800-HvolP;30050-UpperPDVR;…). Confirm whether to keep raw or convert to condensed.
 2. SET 2 and SET 5/6/7 (Extremes/Scalping/Confluence) in new 1.txt are not yet populated from pipeline_out.txt. Confirm whether to auto-fill them.
 3. YMU2026 (YM) capture is deferred.
If left blank, analyze the project state, propose the most strategic next action with brief reasoning, and wait for confirmation before proceeding.]
---
```
