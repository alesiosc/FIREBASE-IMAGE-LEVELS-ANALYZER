import sys, re, json, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\pipeline_out.txt"
TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
log = []
def L(s): log.append(str(s))
try:
    sys.path.insert(0, r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2\backup_before_complete_levels_fix_20260711_200823\packages\analysis-service")
    from services import grouping_service, analysis_service

    def parse_block(text):
        out = {}
        for line in text.splitlines():
            line = line.strip()
            if not line.startswith("$"):
                continue
            sym, rest = line.split(":", 1)
            sym = sym.strip().lstrip("$")
            base = re.sub(r"U\d{4}$", "", sym)
            toks = [t.strip() for t in rest.split(",")]
            levels = []
            for i in range(0, len(toks) - 1, 2):
                name = toks[i]
                try:
                    v = float(toks[i + 1])
                except Exception:
                    continue
                levels.append({"name": name, "value": v, "ticker": base,
                               "source_ticker": base, "group": "uncategorized", "source_image": ""})
            out.setdefault(base, []).extend(levels)
        return out

    gamma = parse_block(open(TMP + r"\gamma_block.txt", encoding="utf-8").read())
    blind = parse_block(open(TMP + r"\blind_block.txt", encoding="utf-8").read())

    report = []
    for base in ["ES", "NQ", "QQQ", "SPX", "SPY"]:
        lv = gamma.get(base, []) + blind.get(base, [])
        if not lv:
            L("NO LEVELS for " + base); continue
        grouped = grouping_service.group_levels(lv)
        res = analysis_service.analyze_levels(grouped, zone_threshold=3.0)
        report.append("=" * 60)
        report.append("TICKER: " + base + "  (levels=%d  grouped=%d)" % (len(lv), len(grouped)))
        report.append("-" * 60)
        report.append(res.get("detailed_output", ""))
        report.append("SUMMARY: " + str(res.get("summary_string", "")))
        report.append("")
        L("OK " + base + " zones=%d" % len(res.get("zones", [])))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    L("WROTE " + OUT)
except Exception:
    L("FATAL " + traceback.format_exc()[-1500:])
with open(TMP + r"\pipeline_log.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))
