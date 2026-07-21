# PROJECT CONTINUATION DOCUMENT
## Session 3 — 17-Jul-2026

### 1. PROJECT IDENTITY

- **Project Name:** Firebase Image Levels Analyzer (working copy: `FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2`)
- **What This Project Is:** A Python/FastAPI service that ingests MenthorQ options-levels data (originally via OCR of a screenshot, now shifting toward live UI/API capture) and runs a multi-stage analysis pipeline (grouping → zone/confluence/tier analysis, GEX, 0DTE, blindspots) to surface tradable levels.
- **Primary Objective:** Validate a clean, ground-truth capture of the **Gamma Levels EOD** and **Blindspots** blocks from the live MenthorQ `/en/levels` UI through the existing analysis pipeline, then (later) replace the legacy OCR ingestion with this UI/API capture. Code changes are NOT yet authorized — this phase is data capture + validation only.
- **Strategic Intent:** Produce trustworthy level data so the analysis pipeline can run on verified input instead of fragile OCR. Long term: automated, reproducible level capture for ES/NQ/QQQ/SPX/SPY (and later YM).
- **Hard Constraints:**
  - Do NOT modify existing pipeline/OCR code yet — capture + validate first.
  - Tickers for capture: `ESU2026→ES`, `NQU2026→NQ`, plus `QQQ`, `SPX`, `SPY` (and later `YMU2026`, deferred by user).
  - Must capture BOTH perspectives the user described: an "ES-first" capture and an "NQ-first" capture.

### 2. WHAT EXISTS RIGHT NOW

- **What is built and working:**
  - ✅ CDP automation harness against a local Chrome on debug port **9230** (target page = `dashboard.menthorq.io/en/levels`).
  - ✅ `gamma_block.txt` (Gamma Levels EOD for ES/NQ/QQQ/SPX/SPY) — built earlier from the API, confirmed to match the GUI exactly.
  - ✅ `blind_block.txt` (Blindspots for ES/NQ/QQQ/SPX/SPY) — recovered from a pre-reload UI capture (`ui_ticker.txt`) via `_recover_blind.py`.
  - ✅ The analysis pipeline is runnable: `group_levels` (active) + `analyze_levels` (backup copy) executed successfully in a prior session, writing `pipeline_out.txt` (zones, T1/T2 tiers, confluence). ES example verified.
- **What is partially built:**
  - ✅ UI capture automation (`_ui_*.py` + `js_*.js` helpers) now WORKS end-to-end. The "select tickers → set level type → Search → copy `<pre>`" sequence produces fresh-from-UI blocks with all 5 tickers (ES, NQ, QQQ, SPX, SPY). Verified this session: `gamma_block.txt` (1561 chars) and `blind_block.txt` (772 chars) captured from the live GUI, then `_run_pipeline.py` regenerated `pipeline_out.txt` (ES zones=6, NQ zones=6, QQQ=8, SPX=7, SPY=6).
- **What is broken or blocked:**
  - ⚠️ **RESOLVED — prior assumption was WRONG (corrected later):** The original blocker rested on two false premises, both corrected in a later session (see line 63 / Resume prompt): (1) the header "Symbol search" result click is a **navigator** — it routes the page to `/en/chats` — NOT an "add ticker" control; (2) the "Select Tickers" palette is a full **cmdk picker of ALL ~1393 tickers**, not only already-added ones — typing `NQU2026` filters to exactly `NQU2026`, and clicking that item ADDS NQ to the selected ticker set. So NQ is added via the **Select Tickers palette**, not the header search. The NQ-perspective capture is therefore possible.
- **What has NOT been started yet:**
  - YMU2026 capture (user-deferred).
  - Replacing OCR code with the new capture (explicitly not started; not authorized).
  - ✅ DONE: `gamma_block.txt` / `blind_block.txt` written straight from the GUI `<pre>` (this session).

### 3. ARCHITECTURE & TECHNICAL MAP

- **Tech stack / tools / platforms:**
  - Python 3 venv at `<project>\venv\Scripts\python.exe`.
  - `websocket-client` for CDP; `urllib` for the `http://localhost:9230/json` target list.
  - Chrome launched with `--remote-debugging-port=9230` (user-scoped, already authenticated to MenthorQ).
  - Node-free; all browser scripting is injected JS evaluated via `Runtime.evaluate` (returnByValue).
- **Key data structures, tables, files, or repos:**
  - `packages/analysis-service/services/grouping_service.py` → `group_levels()` (ACTIVE).
  - `backup_before_complete_levels_fix_20260711_200823/packages/analysis-service/services/analysis_service.py` → `analyze_levels()` (**ONLY** location; active `services/` does NOT contain `analyze_levels`).
  - `packages/analysis-service/services/menthorq_source.py` → `fetch_gamma_levels`, `fetch_swing_levels`, `collect_levels` (API path; relies on Bearer token in `head.txt`, currently likely EXPIRED — API returned 404s).
  - Capture artifacts in `C:\Users\Cameron\AppData\Local\Temp\opencode\`: `gamma_block.txt`, `blind_block.txt`, `pipeline_out.txt`, `ui_*.txt` logs, `head.txt`.
  - Helper scripts live in the project root: `js_*.js` (injected browser JS) and `_ui_*.py` (Python drivers).
- **How the system works end-to-end:**
  1. Open `/en/levels`, ensure the desired tickers are selected (user flow below).
  2. Set level type = "Gamma Levels EOD" → Search → copy the `<pre>` block → `gamma_block.txt`.
  3. Set level type = "Blindspots" → Search → copy the `<pre>` block → `blind_block.txt`.
  4. Parse each `$SYM:` line into `level` dicts, run `group_levels`, then `analyze_levels` → zones/tiers/confluence (`pipeline_out.txt`).
- **Naming conventions or standards in use:**
  - Ticker labels in UI use futures root + expiry (e.g., `ESU2026`); API/levels use root (`ES`). Map accordingly.
  - Block format: `Gamma  $SYM: Call Resistance,val,Put Support,val,HVL,val,1D Min,val,1D Max,val,Call Resistance 0DTE,val,Put Support 0DTE,val,HVL 0DTE,val,Gamma Wall 0DTE,val,GEX 1..10,vals` and `Blindspots  $SYM: BL 1,val ... BL 10,val`.
- **External dependencies:**
  - MenthorQ dashboard (requires authenticated Chrome session on 9230).
  - MenthorQ API (requires live Bearer token — currently expired; don't rely on it).

### 4. RECENT WORK — WHAT JUST HAPPENED (HIGH PRIORITY)

- **What was worked on in this session:**
  - Mapped the `/en/levels` ticker-selection UX in detail via CDP DOM probes and trusted mouse clicks.
  - Attempted to add `NQU2026` to the ticker set so the NQ-perspective block can be captured.
- **What decisions were made and WHY:**
  - Discovered the header `<span class="text-sm font-medium">ESU2026</span>` is NOT a plain text node — it sits inside a `button` (`cls: flex h-full w-40 items-center gap-2 px-4`). We use **DOM `.click()`** (not CDP mouse) to open the "Symbol search" dialog, because the mouse click silently does nothing on that chip.
  - **CORRECTED (later session — this earlier claim was wrong):** "Select Tickers" is a `role=combobox` whose `DOM .click()` opens a **cmdk** palette of ALL available tickers (~1393, including `NQU2026` — verified by typing `NQU2026`, which filtered the list to exactly `NQU2026`). Clicking that filtered item ADDS NQ to the selected ticker set. The header "Symbol search" dialog is a **navigator** (its result click routes the page to `/en/chats`), so it is NOT the mechanism to add NQ — use the **Select Tickers palette** instead.
  - Confirmed the page has **two** `ESU2026` spans (header ~x232/y24, sidebar ~x1022/y68) and **two** `role=combobox` ("Select Tickers" and "Gamma Levels EOD") — selectors must disambiguate.
- **What changed in the system:**
  - New helper files: `js_nq_row.js`, `js_dialog_html.js`, `js_dialog_results.js`, `js_popover_probe.js`, `js_combobox_click.js`, `js_click_header_ticker.js`, `js_ticker_area.js`, etc.
  - New drivers: `_ui_addnq.py`, `_ui_addnq2.py`, `_ui_sel2.py`, `_ui_diag.py`.
  - Logs: `ui_addnq.txt`, `ui_addnq2.txt`, `ui_sel2.txt`, `ui_diag.txt`.
- **What was discussed but NOT yet implemented:**
  - ✅ DONE (this session): the full UI capture of the ES-perspective and NQ-perspective `<pre>` blocks for BOTH Gamma Levels EOD and Blindspots. The single `<pre>` includes all selected tickers, so one capture per level-type covers both ES and NQ perspectives.
  - YMU2026 capture (deferred).
- **Open threads or unresolved questions:**
  - ✅ RESOLVED: The header "Symbol search" result card IS clickable (a `<BUTTON>` with `onClick`, center ~668,448) and switching the active symbol to `NQU2026` works — BUT it is a **navigator**: clicking the result navigates the page to `/en/chats`, so it does NOT add NQ to the levels ticker set. Therefore NQ is added via the **Select Tickers** palette instead (see corrected note on line 63).
  - ✅ RESOLVED: How to add NQ. The real, working flow (verified this session): click the "Select Tickers" `role=combobox` (its trigger text is "Select Tickers" when empty, or the chosen ticker when set); in the cmdk palette, click each ticker one-by-one — **each click ACCUMULATES a badge** (multi-select). IMPORTANT: a rapid `element.click()` can race React's async state and appear to replace; give ~700ms between clicks. Also, ignore the `data-state="checked"` attribute on the first list item — it is a stale false-positive (no badge) after reload; rely on the trigger **badges** as the source of truth. Select ESU2026, NQU2026, QQQ, SPX, SPY → all 5 badges appear. Then set level type (the OTHER `role=combobox`, text "Gamma Levels EOD"/"Blindspots"), click Search, copy `<pre>`.

### 5. WHAT COULD GO WRONG

- **Known bugs or issues:**
  - PowerShell pipe corruption: chaining many `| sqz.exe compress --cmd ...` stages mangles the command (observed: path became `...\sqz\bin\sqz.exe`). Keep pipe chains short or have Python write results to the temp file and read that file instead.
  - `analyze_levels` is ONLY in the backup copy — if someone "cleans up" backups, the pipeline breaks.
- **Edge cases to watch for:**
  - The two `ESU2026` spans and two `role=combobox` — always scope selectors to the header chip / the correct combobox.
  - Bearer token expiry — API path (`menthorq_source.py`) will 404; rely on UI capture, not API.
- **Technical debt or shortcuts taken:**
  - ✅ RESOLVED: `gamma_block.txt` and `blind_block.txt` are now fresh-from-UI `<pre>` captures (this session), not API-derived or stale. They contain all 5 tickers.
- **Assumptions being made that could be wrong:**
  - That the Symbol-search result adds a ticker (FALSE — it navigates to `/en/chats`; use the Select Tickers palette). That the Select Tickers palette lists only already-added tickers (FALSE — it lists all ~1393; type to filter). Both corrected above.
  - That the active Chrome on 9230 stays logged in — if the session expires, navigation still loads `/en/levels` but data/levels won't populate.

### 6. HOW TO THINK ABOUT THIS PROJECT

1. **Core pattern / philosophy:** Capture-first, validate-before-replace. The pipeline is treated as a trusted oracle; our job is to feed it verified input. Never bypass or rewrite the pipeline to "make capture easier" — fix capture instead.
2. **Most common mistake a new person would make:** Trying to add NQ through the header "Symbol search" dialog (its result click NAVIGATES to `/en/chats` — it does NOT add a ticker) instead of through the "Select Tickers" cmdk palette. Also: using CDP mouse clicks on the header chip (does nothing) instead of DOM `.click()`; and assuming the Select Tickers palette lists only already-added tickers (it lists ALL ~1393).
3. **Looks like it should be refactored but intentionally should NOT:** The split between active `services/` (has `group_levels`) and the backup copy (has `analyze_levels`). It's a historical artifact; leave it — moving `analyze_levels` into active is out of scope and risky until the user asks.

### 7. DO NOT TOUCH LIST

- Do NOT refactor stable, working systems without being asked.
- Do NOT redesign architecture unless explicitly instructed.
- Do NOT modify existing OCR/pipeline code in this phase (capture + validate only).
- Preserve existing naming conventions (futures labels vs roots).
- Maintain the backup copy containing `analyze_levels` — do not delete it.
- Ask before introducing new frameworks, libraries, or dependencies.
- Keep CDP automation non-destructive: never navigate away from `/en/levels` except to reload it; never log the session out.

### 8. CONFIDENCE & FRESHNESS

  - ✅ HIGH — CDP connection on 9230 live; header chip `.click()` opens Symbol search (but its result click NAVIGATES to `/en/chats`); Select Tickers is a cmdk palette of ALL ~1393 tickers (typing `NQU2026` filters to it and clicking ADDS NQ); `gamma_block.txt`/`blind_block.txt`/`pipeline_out.txt` exist and pipeline ran.
- ✅ HIGH (re-verified this session) — `analyze_levels` exists ONLY in `backup_before_complete_levels_fix_20260711_200823/.../analysis_service.py`.
- ⚠️ MEDIUM — Bearer token expiry status (assumed expired from earlier 404s; not re-tested this session).
- ❓ LOW — Exact clickable element inside the Symbol-search result card that adds a ticker (root cause of current blocker, unconfirmed).
- ❓ LOW — Whether the Symbol-search dialog is a multi-add picker vs. a global symbol switcher.

---
---

## RESUME PROMPT (copy-paste into a fresh conversation)

Read the attached `AI_Continuation_Document-17-Jul-2026-1430.md` in full before doing anything.

You are resuming a capture-and-validate task on the Firebase Image Levels Analyzer project (root: `D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2`). Your environment is a Python venv + a Chrome on CDP debug port 9230 already authenticated to `dashboard.menthorq.io/en/levels`.

Step 1 — Read the Continuation Document above completely and internalize the architecture, the Do-Not-Touch list, and especially the current **blocker**: clicking a result in the header "Symbol search" dialog does not add the ticker in automation, so `NQU2026` cannot be added and the NQ-perspective capture is blocked. Note the key facts: the header `ESU2026` chip must be clicked via DOM `.click()` (not CDP mouse), but its Symbol-search result click NAVIGATES to `/en/chats` (it is a navigator, NOT an add-ticker control); NQ is added via the "Select Tickers" combobox, which opens a cmdk palette of ALL ~1393 tickers (typing `NQU2026` filters to it and clicking ADDS it); `analyze_levels` lives only in `backup_before_complete_levels_fix_20260711_200823/.../analysis_service.py`.

Step 2 — Check for a USER DIRECTIVE below.

Step 3 — Summarize your understanding of the current project state in 3–5 sentences (focus on: what's captured, what the pipeline does, and the exact blocker preventing NQ capture).

Step 4 — Confirm the next action you will take (proposed: open the "Select Tickers" combobox, type `NQU2026`, click the filtered `NQU2026` item to ADD NQ to the selected set, then capture Gamma Levels EOD + Blindspots `<pre>` for both ES-first and NQ-first perspectives, save `gamma_block.txt`/`blind_block.txt`, re-run the pipeline to `pipeline_out.txt`, and report for validation).

Step 5 — Ask clarification questions ONLY if something blocks execution.

Step 6 — Begin working.

---
USER DIRECTIVE (fill in or leave blank):

[Resolve the Symbol-search result-click blocker so NQU2026 can be added, then complete the full UI capture of the Gamma Levels EOD and Blindspots blocks for both the ES-first and NQ-first perspectives, save them as gamma_block.txt / blind_block.txt, and re-run the pipeline to produce pipeline_out.txt. Then report for validation before any code changes.]
---
