import json, re, requests, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\api_blind.txt"
log = []
def L(s): log.append(str(s))
try:
    txt = open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\head.txt", encoding="utf-8").read()
    tok = re.search(r'"Authorization":\s*"Bearer ([^"]+)"', txt).group(1)
    BASE = "https://gateway.menthorq.io/clickhouse-api/api/web/v1/"
    H = {"Authorization": "Bearer " + tok, "Referer": "https://dashboard.menthorq.io/", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
    cands = [
        "gamma-insights/ESU2026/blindspots",
        "gamma-insights/ESU2026/eod",
        "gamma-levels/ESU2026/blindspots",
        "request-levels/ESU2026",
        "levels/ESU2026/blindspots",
        "gamma-insights/ESU2026/swing",
    ]
    for c in cands:
        url = BASE + c
        try:
            r = requests.get(url, headers=H, timeout=20)
            body = r.text[:200]
            L(c + " -> " + str(r.status_code) + " | " + body.replace("\n", " ")[:180])
        except Exception as e:
            L(c + " -> ERR " + str(e)[:120])
    ws = None
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
