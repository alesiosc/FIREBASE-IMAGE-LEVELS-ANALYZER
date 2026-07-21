"""Live MenthorQ data source for the Firebase Image Levels Analyzer."""
from __future__ import annotations

import json
import os
import re
import time
import urllib.request
import websocket
from typing import Any, Dict, List, Optional

import requests

try:
    from .grouping_service import group_levels
except ImportError:
    group_levels = None

DEBUG_PORT = 9230
GATEWAY = "https://gateway.menthorq.io/clickhouse-api/api/web/v1"

SYMBOL_TO_TARGET = {
    "ES": "ES", "MES": "ES",
    "NQ": "NQ", "MNQ": "NQ",
    "YM": "YM", "MYM": "YM",
    "RTY": "RTY", "M2K": "RTY",
    "SPX": "SPX", "SPY": "SPY", "QQQ": "QQQ", "DIA": "DIA",
}


def _root_symbol(symbol: str) -> str:
    s = symbol.upper()
    for key in ("MES", "MNQ", "MYM", "M2K", "ES", "NQ", "YM", "RTY", "SPX", "SPY", "QQQ", "DIA"):
        if s.startswith(key):
            return key
    m = re.match(r"([A-Z]{1,3})", s)
    return m.group(1) if m else s


def _cdx_json(url: str) -> Any:
    with urllib.request.urlopen(url, timeout=5) as r:
        return json.loads(r.read().decode())


def _find_menthorq_page(debug_port: int = DEBUG_PORT) -> Optional[Dict[str, Any]]:
    for _ in range(3):
        try:
            targets = _cdx_json(f"http://localhost:{debug_port}/json")
        except Exception:
            time.sleep(0.5)
            continue
        page = next(
            (t for t in targets if t.get("type") == "page" and "menthorq" in t.get("url", "")),
            None,
        )
        if page:
            return page
        time.sleep(0.5)
    return None


def capture_bearer_token(debug_port: int = DEBUG_PORT, timeout: int = 20) -> str:
    page = _find_menthorq_page(debug_port)
    if not page:
        raise RuntimeError("No MenthorQ page open on debug port %d" % debug_port)
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=timeout + 10)
    ws.send(json.dumps({"id": 1, "method": "Network.enable", "params": {}}))
    ws.send(json.dumps({"id": 2, "method": "Page.enable", "params": {}}))
    ws.send(json.dumps({"id": 3, "method": "Page.reload", "params": {"ignoreCache": True}}))
    token = None
    start = time.time()
    while time.time() - start < timeout:
        try:
            ws.settimeout(2)
            msg = json.loads(ws.recv())
        except Exception:
            continue
        if msg.get("method") == "Network.requestWillBeSent":
            headers = msg["params"].get("request", {}).get("headers", {})
            auth = headers.get("Authorization") or headers.get("authorization")
            url = msg["params"].get("request", {}).get("url", "")
            if auth and "gateway.menthorq.io" in url:
                token = auth if auth.lower().startswith("bearer ") else "Bearer " + auth
                break
    ws.close()
    if not token:
        raise RuntimeError("Could not capture MenthorQ Authorization token (logged in?)")
    return token


def _get_json(path: str, token: str, timeout: int = 20) -> Any:
    url = f"{GATEWAY}/{path}"
    headers = {
        "Authorization": token,
        "Referer": "https://dashboard.menthorq.io/",
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json",
    }
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r.json()


def fetch_gamma_levels(symbol: str, token: str, frequency: str = "intraday") -> Dict[str, Any]:
    return _get_json(f"gamma-levels/{symbol}/{frequency}", token)


def fetch_swing_levels(symbol: str, token: str) -> List[Dict[str, Any]]:
    return _get_json(f"swing-levels/{symbol}", token)


def _level(name: str, value: float, ticker: str, source_ticker: str) -> Dict[str, Any]:
    return {
        "name": name,
        "ticker": ticker,
        "source_ticker": source_ticker,
        "group": "uncategorized",
        "value": float(value),
        "source_image": "menthorq",
    }


def to_project_levels(
    symbol: str,
    gamma: Dict[str, Any],
    swing: List[Dict[str, Any]],
    target_ticker: Optional[str] = None,
) -> List[Dict[str, Any]]:
    root = _root_symbol(symbol)
    target = target_ticker or SYMBOL_TO_TARGET.get(root, root)
    source = symbol.upper()
    levels: List[Dict[str, Any]] = []
    direct = [
        ("Call Resistance", gamma.get("call_resistance")),
        ("Call Resistance 0DTE", gamma.get("call_resistance_0dte")),
        ("Put Support", gamma.get("put_support")),
        ("Put Support 0DTE", gamma.get("put_support_0dte")),
        ("Gamma Wall 0DTE", gamma.get("gamma_wall_0dte")),
        ("HVL", gamma.get("hvl")),
        ("HVL 0DTE", gamma.get("hvl_0dte")),
        ("1D Max", gamma.get("max_1d")),
        ("1D Min", gamma.get("min_1d")),
    ]
    for name, val in direct:
        if val is not None:
            levels.append(_level(name, val, target, source))
    gex_vals = [v for k, v in sorted(gamma.items()) if k.startswith("gex_") and v is not None]
    for i, val in enumerate(gex_vals, start=1):
        levels.append(_level(f"GEX {i}", val, target, source))
    for s in swing or []:
        date = s.get("date", "")
        direction = s.get("direction", "")
        trig = s.get("trigger")
        band = s.get("band")
        if trig is not None:
            levels.append(_level(f"SWING {direction} trigger {date}", trig, target, source))
        if band is not None:
            levels.append(_level(f"SWING {direction} band {date}", band, target, source))
    return levels


def collect_levels(
    symbol: str,
    debug_port: int = DEBUG_PORT,
    frequency: str = "intraday",
    target_ticker: Optional[str] = None,
    token: Optional[str] = None,
) -> List[Dict[str, Any]]:
    if not token:
        token = capture_bearer_token(debug_port)
    gamma = fetch_gamma_levels(symbol, token, frequency)
    swing = fetch_swing_levels(symbol, token)
    levels = to_project_levels(symbol, gamma, swing, target_ticker)
    if group_levels is not None:
        levels = group_levels(levels)
    return levels


if __name__ == "__main__":
    sym = "ESU2026"
    tok = capture_bearer_token(DEBUG_PORT)
    g = fetch_gamma_levels(sym, tok)
    s = fetch_swing_levels(sym, tok)
    lv = to_project_levels(sym, g, s)
    grouped = group_levels(lv) if group_levels else lv
    out = {"symbol": sym, "raw_gamma": g, "raw_swing": s, "grouped_levels": grouped}
    print(json.dumps(out, indent=2, default=str))
