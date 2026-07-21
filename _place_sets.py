import re, shutil

TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
DOC = r"C:\Users\Cameron\Documents\new 1.txt"

def parse_block(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("$"):
            continue
        sym, rest = line.split(":", 1)
        base = re.sub(r"U\d{4}$", "", sym.strip().lstrip("$"))
        toks = [t.strip() for t in rest.split(",")]
        pairs = []
        for i in range(0, len(toks) - 1, 2):
            vstr = toks[i + 1]
            try:
                float(vstr)
            except Exception:
                continue
            pairs.append((toks[i], vstr))
        out[base] = {"sym": sym.strip().lstrip("$"), "pairs": pairs, "raw": line}
    return out

gamma = parse_block(open(TMP + r"\gamma_block.txt", encoding="utf-8").read())
blind = parse_block(open(TMP + r"\blind_block.txt", encoding="utf-8").read())

def fmt_line(sym, pairs):
    return sym + ": " + ", ".join("%s, %s" % (n, v) for n, v in pairs)

content = {}
for base in ["NQ", "ES"]:
    g = gamma.get(base, {"sym": "$" + base + "U2026", "pairs": [], "raw": ""})
    b = blind.get(base, {"sym": "$" + base + "U2026", "pairs": [], "raw": ""})
    sym = g["sym"]
    set1 = fmt_line(sym, g["pairs"])
    set5 = fmt_line(sym, [(n, v) for n, v in g["pairs"] if "1d" in n.lower()])
    set6 = fmt_line(sym, [(n, v) for n, v in g["pairs"] if "0dte" in n.lower()])
    set7 = b["raw"] if b["raw"] else fmt_line(sym, b["pairs"])
    content[base] = {"1": set1, "5": set5, "6": set6, "7": set7}

shutil.copy2(DOC, DOC + ".bak_sets")
lines = open(DOC, encoding="utf-8").read().split("\n")
out = []
i = 0
SKIP_TO = {"1", "5", "6", "7"}
while i < len(lines):
    line = lines[i]
    m = re.match(r"^\s*(\S+)\s+SET\s*(\d)", line)
    if m and m.group(2) in SKIP_TO and "BK" not in line.upper():
        ticker = re.sub(r"U\d{4}$", "", m.group(1))
        s = m.group(2)
        out.append(line)
        i += 1
        # skip existing content lines until blank or next SET/section
        while i < len(lines) and lines[i].strip() != "" and not re.match(r"^\s*\S+\s+SET", lines[i]):
            i += 1
        if ticker in content and s in content[ticker]:
            out.append(content[ticker][s])
        out.append("")
        continue
    out.append(line)
    i += 1

open(DOC, "w", encoding="utf-8").write("\n".join(out))
for base in ["NQ", "ES"]:
    for s in ["1", "5", "6", "7"]:
        print(base, "SET", s, "->", content[base][s][:90])
print("written")
