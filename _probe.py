import sys, re
BASE = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2"
TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
sys.path.insert(0, BASE + r"\backup_before_complete_levels_fix_20260711_200823\packages\analysis-service")
from services import grouping_service, analysis_service

def parse_block(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("$"):
            continue
        sym, rest = line.split(":", 1)
        base = re.sub(r"U\d{4}$", "", sym.strip().lstrip("$"))
        toks = [t.strip() for t in rest.split(",")]
        for i in range(0, len(toks) - 1, 2):
            name = toks[i]
            try:
                v = float(toks[i + 1])
            except Exception:
                continue
            out.setdefault(base, []).append({
                "name": name, "value": v, "ticker": base,
                "source_ticker": base, "group": "uncategorized", "source_image": ""
            })
    return out

gamma = parse_block(open(TMP + r"\gamma_block.txt", encoding="utf-8").read())
blind = parse_block(open(TMP + r"\blind_block.txt", encoding="utf-8").read())

all_levels = []
for base in ["NQ", "ES", "SPX", "QQQ", "SPY", "DIA", "RTY", "YM"]:
    all_levels += gamma.get(base, []) + blind.get(base, [])

print("TOTAL LEVELS FED:", len(all_levels))
grouped = grouping_service.group_levels(all_levels)
res = analysis_service.analyze_levels(grouped, zone_threshold=3.0)
print("=== SUMMARY STRING (raw, as fed) ===")
print(res.get("summary_string", ""))
