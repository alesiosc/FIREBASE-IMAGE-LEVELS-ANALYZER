import re, shutil

TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
DOC = r"C:\Users\Cameron\Documents\new 1.txt"

BLK_LABELS = ["HvolC", "HvolP", "UpperPDVR", "LowerPDVR", "UpperCDVR",
              "LowerCDVR", "UpperHvolRange", "LowerHvolRange", "LastCBlock", "LastPBlock"]

def parse_blind(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("$"):
            continue
        sym, rest = line.split(":", 1)
        base = re.sub(r"U\d{4}$", "", sym.strip().lstrip("$"))
        toks = [t.strip() for t in rest.split(",")]
        vals = []
        for i in range(1, len(toks), 2):
            try:
                vals.append(float(toks[i]))
            except Exception:
                break
        out[base] = vals
    return out

def condense(vals):
    parts = []
    for lab, v in zip(BLK_LABELS, vals):
        parts.append("%g-%s" % (v, lab))
    return ";".join(parts)

blind = parse_blind(open(TMP + r"\blind_block.txt", encoding="utf-8").read())
cond = {k: condense(v) for k, v in blind.items()}

shutil.copy2(DOC, DOC + ".condbak")
lines = open(DOC, encoding="utf-8").read().split("\n")
out = []
i = 0
while i < len(lines):
    line = lines[i]
    m = re.match(r"^\s*(\S+)\s+SET\s*4", line)
    if m and "BK" in line.upper():
        ticker = m.group(1)
        base = re.sub(r"U\d{4}$", "", ticker)
        out.append(line)
        i += 1
        while i < len(lines) and lines[i].strip() != "" and not re.match(r"^\s*\S+\s+SET", lines[i]):
            i += 1
        if base in cond:
            out.append(cond[base])
        out.append("")
        continue
    out.append(line)
    i += 1

open(DOC, "w", encoding="utf-8").write("\n".join(out))
for k, v in cond.items():
    print(k, "->", v)
print("done")
