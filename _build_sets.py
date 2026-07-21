import sys, re, shutil, statistics

BASE = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2"
TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
DOC = r"C:\Users\Cameron\Documents\new 1.txt"
BAK = r"C:\Users\Cameron\Documents\new 1.bak.txt"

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


def load(sec):
    return (
        parse_block(open(TMP + (r"\gamma_%s.txt" % sec), encoding="utf-8").read()),
        parse_block(open(TMP + (r"\blind_%s.txt" % sec), encoding="utf-8").read()),
    )


# ---- conversion: each section's combined levels -> that section's native scale ----
def get_conversion_factors(target):
    sym = {"NQ": "NQ=F", "ES": "ES=F", "YM": "YM=F", "RTY": "RTY=F",
           "SPX": "^SPX", "QQQ": "QQQ", "SPY": "SPY", "DIA": "DIA"}
    try:
        import yfinance as yf
        tp = yf.Ticker(sym[target]).info.get("regularMarketPrice") or yf.Ticker(sym[target]).info.get("previousClose")
        if not tp:
            raise ValueError("no target price")
        f = {}
        for t, s in sym.items():
            p = yf.Ticker(s).info.get("regularMarketPrice") or yf.Ticker(s).info.get("previousClose")
            if not (p and p > 0):
                raise ValueError("bad price " + t)
            f[t] = tp / p
        print(target, "factors (live):", f)
        return f
    except Exception as ex:
        # fallback: anchor every ticker to the TARGET ticker's captured median
        def med(base):
            g, b = load(target)
            return statistics.median([z["value"] for z in g.get(base, []) + b.get(base, [])]) if (g.get(base) or b.get(base)) else None
        tgt = med(target)
        f = {}
        for t in sym:
            m = med(t)
            f[t] = (tgt / m) if (tgt and m) else 1.0
        print(target, "factors (derived):", f, "reason:", ex)
        return f


def to_scale(levels, target):
    FACTORS = get_conversion_factors(target)
    out = []
    for z in levels:
        f = FACTORS.get(z.get("ticker"), 1.0)
        nz = dict(z)
        nz["value"] = round(z["value"] * f, 2)
        nz["ticker"] = target
        out.append(nz)
    return out


def analyze_levels_raw(levels, threshold=5.0, grouping_algorithm="auto_merge"):
    grouped = grouping_service.group_levels(levels)
    res = analysis_service.analyze_levels(grouped, zone_threshold=threshold, grouping_algorithm=grouping_algorithm)
    return res.get("summary_string", "")


def parts(s):
    return [p for p in s.split(";") if p.strip()]


def tcount(p, key):
    m = re.search(r"%s=(\d+)" % key, p)
    return int(m.group(1)) if m else 0


def build_sets(levels, threshold=3.0):
    ps = parts(analyze_levels_raw(levels, threshold))
    return {
        "1": ";".join(ps),
        "5": ";".join(p for p in ps if tcount(p, "T1") > 0),
        "6": ";".join(p for p in ps if tcount(p, "T2") > 0),
        "7": ";".join(p for p in ps if tcount(p, "O2") > 0),
    }


content = {}
for sec in ["NQ", "ES", "YM"]:
    g, b = load(sec)
    levels = []
    for base in list(g.keys()) + list(b.keys()):
        levels += g.get(base, [])
        levels += b.get(base, [])
    content[sec] = build_sets(to_scale(levels, sec), 5.0)
    print(sec, "raw levels:", len(levels), "-> SET",
          {s: (content[sec][s].count(";") + 1 if content[sec][s] else 0) for s in ["1", "5", "6", "7"]})

# NOTE: do NOT restore DOC from BAK here — that wiped manually-added SET 2 / SET 4 - BK.
# Edit DOC in place: only FRESH sets (1/5/6/7) get replaced; SET 2/4 are preserved.
text = open(DOC, encoding="utf-8", newline="").read()
lines = re.split(r"\r?\n", text)
out = []
i = 0
FRESH = {("NQ", "1"), ("NQ", "5"), ("NQ", "6"), ("NQ", "7"),
         ("ES", "1"), ("ES", "5"), ("ES", "6"), ("ES", "7"),
         ("YM", "1"), ("YM", "5"), ("YM", "6"), ("YM", "7")}
while i < len(lines):
    line = lines[i]
    m = re.match(r"^\s*(\S+)\s+SET\s*(\d)", line)
    if m:
        ticker = m.group(1)
        s = m.group(2)
        base = re.sub(r"U\d{4}$", "", ticker)
        if (base, s) in FRESH:
            out.append(line)
            i += 1
            body = []
            while i < len(lines) and lines[i].strip() != "" and not re.match(r"^\s*\S+\s+SET", lines[i]):
                body.append(lines[i])
                i += 1
            zones = content.get(base, {}).get(s, "")
            if zones:
                out.append(zones)
            print("  FRESH %s SET %s: skipped %d body lines, wrote %d zone chars" % (base, s, len(body), len(zones)))
            continue
        else:
            out.append(line)
            i += 1
            preserved = []
            while i < len(lines) and lines[i].strip() != "" and not re.match(r"^\s*\S+\s+SET", lines[i]):
                preserved.append(lines[i])
                out.append(lines[i])
                i += 1
            print("  KEPT  %s SET %s: preserved %d body lines" % (base, s, len(preserved)))
            continue
    out.append(line)
    i += 1

open(DOC, "w", newline="", encoding="utf-8").write("\r\n".join(out))
print("written")
