import json, re, requests, traceback
log = []
def L(s): log.append(str(s))
try:
    TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
    # recover blindspots block from ui_ticker.txt
    txt = open(TMP + r"\ui_ticker.txt", encoding="utf-8").read()
    js = txt.split("ticker control dump: ", 1)[1]
    data = json.loads(js)
    page_text = data["tickLike"][0]
    m = re.search(r"\$ESU2026: BL 1.*?\$SPY: BL 10, [\d.]+", page_text, re.S)
    blind = m.group(0) if m else "NOT_FOUND"
    open(TMP + r"\blind_block.txt", "w", encoding="utf-8").write(blind)
    L("blind block recovered len=" + str(len(blind)))

    # build gamma EOD block from API (same source the GUI uses)
    head = json.load(open(TMP + r"\head.txt", encoding="utf-8"))
    tok = list(head.values())[0]["Authorization"]
    H = {"Authorization": tok, "Referer": "https://dashboard.menthorq.io/", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
    base = "https://gateway.menthorq.io/clickhouse-api/api/web/v1"
    sym_map = {"ESU2026": "ES", "NQU2026": "NQ", "QQQ": "QQQ", "SPX": "SPX", "SPY": "SPY"}
    order = ["ESU2026", "NQU2026", "QQQ", "SPX", "SPY"]
    out = []
    for sym in order:
        r = requests.get("%s/gamma-levels/%s/eod" % (base, sym), headers=H, timeout=20)
        g = r.json()
        parts = [
            "Call Resistance", g.get("call_resistance"),
            "Put Support", g.get("put_support"),
            "HVL", g.get("hvl"),
            "1D Min", g.get("min_1d"),
            "1D Max", g.get("max_1d"),
            "Call Resistance 0DTE", g.get("call_resistance_0dte"),
            "Put Support 0DTE", g.get("put_support_0dte"),
            "HVL 0DTE", g.get("hvl_0dte"),
            "Gamma Wall 0DTE", g.get("gamma_wall_0dte"),
        ]
        for i in range(1, 11):
            parts += ["GEX %d" % i, g.get("gex_%d" % i)]
        s = "$%s: " % sym + ", ".join(str(p) for p in parts)
        out.append(s)
    gamma = "\n\n".join(out)
    open(TMP + r"\gamma_block.txt", "w", encoding="utf-8").write(gamma)
    L("gamma block len=" + str(len(gamma)))
    L("gamma head: " + gamma[:160])
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\build_blocks.txt", "w", encoding="utf-8").write("\n".join(log))
