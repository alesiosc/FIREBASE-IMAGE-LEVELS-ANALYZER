"""OCR extraction for the Firebase Image Levels Analyzer.

Important model:
- The ticker in "Calculated From (...)" is SOURCE metadata.
- The displayed values are already converted to the TARGET analysis scale.
- A complete NQ/ES analysis contains 10 images (5 blind + 5 gamma).
- A complete YM analysis contains 14 images (7 blind + 7 gamma).
"""
from __future__ import annotations

import logging
import re
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import cv2
import numpy as np
import pytesseract

logger = logging.getLogger(__name__)

# Blank-header/target scale rules. Inclusive boundaries.
VALID_TARGET_RANGES: Dict[str, Tuple[float, float]] = {
    "NQ": (25000.0, 35000.0),
    "ES": (4000.0, 10000.0),
    "YM": (35000.000001, 70000.0),
}

GAMMA_NAMES: Tuple[str, ...] = (
    "1D Max",
    "1D Min",
    "Call Resistance",
    "Call Resistance 0DTE",
    "GEX 1",
    "GEX 2",
    "GEX 3",
    "GEX 4",
    "Gamma Wall 0DTE",
    "HVL",
    "HVL 0DTE",
    "Put Support",
    "Put Support 0DTE",
)

SOURCE_ALIASES = {
    "MNQ": "NQ", "NQ": "NQ",
    "MES": "ES", "ES": "ES",
    "MYM": "YM", "YM": "YM",
    "M2K": "RTY", "RTY": "RTY",
    "SPX": "SPX", "SPY": "SPY", "QQQ": "QQQ", "DIA": "DIA",
}


def _clean_ocr_text(text: str) -> str:
    text = (text or "").replace("—", "-").replace("–", "-")
    text = re.sub(r"\s*\.\s*", ".", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_source_ticker(header_text: str) -> Optional[str]:
    """Read source metadata from a header such as `(ESU2026)` or `(SPX)`."""
    text = _clean_ocr_text(header_text).upper()

    # Prefer bracketed content after FROM. Contract suffixes are allowed.
    candidates = re.findall(r"\(([A-Z0-9]{2,12})\)", text)
    for raw in candidates:
        # Longest aliases first so MNQ does not collapse to NQ accidentally.
        for alias in sorted(SOURCE_ALIASES, key=len, reverse=True):
            if raw.startswith(alias):
                return SOURCE_ALIASES[alias]

    # OCR may drop brackets. Only inspect header-like text, never data rows.
    if any(token in text for token in ("KEY LEVEL", "CALCUL", "FROM", "VALUE")):
        for alias in sorted(SOURCE_ALIASES, key=len, reverse=True):
            if re.search(rf"\b{re.escape(alias)}(?:[A-Z]\d{{2,4}})?\b", text):
                return SOURCE_ALIASES[alias]
    return None


def fix_partial_level_names(name: str) -> str:
    """Normalize OCR variants to the canonical level names used by the UI."""
    raw = _clean_ocr_text(name)
    upper = raw.upper().replace("ODTE", "0DTE").replace("O DTE", "0DTE")
    upper = upper.replace("0 DTE", "0DTE")

    # Blind spots. Non-digit OCR artifacts are repaired after all rows are parsed.
    if upper.startswith("BL"):
        m = re.search(r"BL\s*([0-9]{1,2})", upper)
        return f"BL {int(m.group(1))}" if m else "BL OCR_ERROR"

    if re.search(r"\b1D\s*MAX\b", upper):
        return "1D Max"
    if re.search(r"\b1D\s*MIN\b", upper):
        return "1D Min"
    if "CALL" in upper and "RESIST" in upper:
        return "Call Resistance 0DTE" if "0DTE" in upper else "Call Resistance"
    if "PUT" in upper and "SUPPORT" in upper:
        return "Put Support 0DTE" if "0DTE" in upper else "Put Support"
    if "GAMMA" in upper and "WALL" in upper:
        return "Gamma Wall 0DTE" if "0DTE" in upper else "Gamma Wall"
    if "HVL" in upper:
        return "HVL 0DTE" if "0DTE" in upper else "HVL"
    m = re.search(r"\bGEX\s*([1-4])\b", upper)
    if m:
        return f"GEX {m.group(1)}"
    return raw


def determine_ticker_by_format(value_str: str, source_image: str | None = None) -> Optional[str]:
    """Infer target ticker only when a table header is blank.

    NQ is explicitly 25,000 through 35,000 inclusive and must have five digits
    before the decimal. YM is normally resolved by the 14-image batch rule.
    """
    cleaned = re.sub(r"[^0-9.]", "", str(value_str))
    try:
        value = float(cleaned)
    except (TypeError, ValueError):
        return None

    integer_digits = len(str(abs(int(value))))
    if integer_digits == 5 and 25000.0 <= value <= 35000.0:
        return "NQ"
    if integer_digits == 4 and 4000.0 <= value <= 10000.0:
        return "ES"
    if integer_digits == 5 and value > 35000.0 and value <= 70000.0:
        return "YM"
    if integer_digits == 3:
        return "SPY"
    return None


def parse_ocr_text_for_levels(text: str) -> List[Dict[str, Any]]:
    """Compatibility parser used by existing unit tests and diagnostics."""
    results: List[Dict[str, Any]] = []
    for match in re.finditer(r"(?<!\d)(\d{2,6}(?:\.\d+)?)(?!\d)", text or ""):
        value = float(match.group(1))
        ticker = determine_ticker_by_format(match.group(1)) or "SPY"
        results.append({"name": "OCR Level", "ticker": ticker, "source_ticker": ticker, "group": "uncategorized", "value": value})
    return results


def _preprocess_for_ocr(image: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if float(np.mean(gray)) < 128:
        gray = cv2.bitwise_not(gray)
    return cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)


def _parse_lines(text: str) -> Tuple[Optional[str], List[Tuple[str, float]]]:
    lines = [_clean_ocr_text(line) for line in (text or "").splitlines()]
    lines = [line for line in lines if line]
    header = " ".join(lines[:2])
    source_ticker = extract_source_ticker(header)

    rows: List[Tuple[str, float]] = []
    for line in lines:
        upper = line.upper()
        if "KEY LEVEL" in upper or ("VALUE" in upper and not re.search(r"\d", upper)):
            continue

        # Price must be the final number on the row. Remove separators/border OCR.
        m = re.search(r"(-?\d{3,6}(?:\.\d+)?)\s*$", line.replace(",", ""))
        if not m:
            continue
        value = float(m.group(1))
        name_part = line[:m.start()].strip(" |:-")
        if not name_part:
            continue
        rows.append((fix_partial_level_names(name_part), value))
    return source_ticker, rows


def _repair_rows(rows: List[Tuple[str, float]]) -> List[Tuple[str, float]]:
    """Repair table labels using the fixed 10-row/13-row layouts."""
    if not rows:
        return rows

    blind_like = sum(1 for name, _ in rows if name.upper().startswith("BL"))
    if blind_like >= max(1, len(rows) // 2):
        # Keep row order and repair any missing BL number from the 1..10 set.
        known = []
        for name, _ in rows:
            m = re.match(r"BL\s*(\d+)", name.upper())
            if m and 1 <= int(m.group(1)) <= 10:
                known.append(int(m.group(1)))
        missing = [n for n in range(1, 11) if n not in set(known)]
        repaired: List[Tuple[str, float]] = []
        for name, value in rows:
            m = re.match(r"BL\s*(\d+)", name.upper())
            if m and 1 <= int(m.group(1)) <= 10:
                repaired.append((f"BL {int(m.group(1))}", value))
            elif missing:
                repaired.append((f"BL {missing.pop(0)}", value))
            else:
                repaired.append((name, value))
        return repaired

    # Gamma tables always have a fixed semantic row order. This also repairs ODTE/GEX OCR.
    if len(rows) == 13:
        return [(GAMMA_NAMES[i], value) for i, (_, value) in enumerate(rows)]
    return rows


def extract_levels_from_image(image_bytes: bytes, source_image: str | None = None) -> List[Dict[str, Any]]:
    """Extract one 2-column level table without validating against the source header scale."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Could not decode image: {source_image or '<unknown>'}")

    processed = _preprocess_for_ocr(image)
    text = pytesseract.image_to_string(processed, config="--oem 3 --psm 6")
    source_ticker, rows = _parse_lines(text)
    rows = _repair_rows(rows)

    # Hard table-shape validation prevents silently saving partial tables.
    table_kind = "blind" if rows and sum(1 for n, _ in rows if n.upper().startswith("BL")) >= len(rows) / 2 else "gamma"
    expected = 10 if table_kind == "blind" else 13
    if len(rows) != expected:
        raise ValueError(
            f"{source_image or 'image'}: expected {expected} {table_kind} rows, OCR extracted {len(rows)}. "
            f"Nothing was saved."
        )

    levels: List[Dict[str, Any]] = []
    for name, value in rows:
        levels.append({
            "name": name,
            # Temporary ticker. main.py replaces this with the batch target ticker.
            "ticker": source_ticker or determine_ticker_by_format(str(value)) or "UNKNOWN",
            "source_ticker": source_ticker,
            "group": "uncategorized",
            "value": float(value),
            "table_kind": table_kind,
        })

    logger.info(
        "Extracted %s rows from %s (kind=%s, source=%s)",
        len(levels), source_image, table_kind, source_ticker or "blank header"
    )
    return levels


def infer_batch_target_ticker(levels: Sequence[Dict[str, Any]], image_count: int) -> str:
    values = [float(level["value"]) for level in levels]
    if not values:
        raise ValueError("No levels were extracted")

    if image_count == 14:
        # YM is structurally distinct: 7 blind + 7 gamma images.
        if not all(30000.0 <= value <= 70000.0 for value in values):
            bad = [v for v in values if not 30000.0 <= v <= 70000.0][:8]
            raise ValueError(f"YM batch contains out-of-range values: {bad}")
        return "YM"

    if image_count != 10:
        raise ValueError(
            f"A complete NQ/ES analysis requires 10 images; YM requires 14. Received {image_count}."
        )

    if all(25000.0 <= value <= 35000.0 and len(str(abs(int(value)))) == 5 for value in values):
        return "NQ"
    if all(4000.0 <= value <= 10000.0 and len(str(abs(int(value)))) == 4 for value in values):
        return "ES"

    bad_preview = values[:12]
    raise ValueError(
        "The 10-image batch is not entirely on one valid NQ or ES target scale. "
        f"NQ must be 25,000-35,000 inclusive; ES must be 4,000-10,000. Sample: {bad_preview}"
    )


def validate_complete_batch(levels_by_image: Sequence[Tuple[str, List[Dict[str, Any]]]]) -> Dict[str, Any]:
    image_count = len(levels_by_image)
    blind_images = sum(1 for _, rows in levels_by_image if rows and rows[0].get("table_kind") == "blind")
    gamma_images = sum(1 for _, rows in levels_by_image if rows and rows[0].get("table_kind") == "gamma")
    all_levels = [level for _, rows in levels_by_image for level in rows]

    if image_count == 10:
        expected = (5, 5, 115)
    elif image_count == 14:
        expected = (7, 7, 161)
    else:
        raise ValueError(f"Expected 10 images for NQ/ES or 14 for YM; received {image_count}.")

    if (blind_images, gamma_images, len(all_levels)) != expected:
        raise ValueError(
            f"Incomplete batch: got {blind_images} blind images, {gamma_images} gamma images, "
            f"and {len(all_levels)} levels; expected {expected[0]}, {expected[1]}, {expected[2]}."
        )

    target = infer_batch_target_ticker(all_levels, image_count)
    source_counts = Counter()
    for _, rows in levels_by_image:
        source = rows[0].get("source_ticker") if rows else None
        source_counts[source or target] += len(rows)
        for level in rows:
            level["ticker"] = target
            level["source_ticker"] = level.get("source_ticker") or target
            level.pop("table_kind", None)

    return {
        "target_ticker": target,
        "levels": all_levels,
        "blind_images": blind_images,
        "gamma_images": gamma_images,
        "source_counts": dict(sorted(source_counts.items())),
    }
