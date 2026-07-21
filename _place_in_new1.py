import re
DOC = r"C:\Users\Cameron\Documents\new 1.txt"
TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
def rd(n): return open(TMP + "\\" + n, encoding="utf-8").read().strip()

nq_g = rd("nq_gamma.txt"); es_g = rd("es_gamma.txt")
nq_b = rd("nq_blind.txt"); es_b = rd("es_blind.txt")

lines = open(DOC, encoding="utf-8").read().split("\n")
out = []
i = 0
while i < len(lines):
    line = lines[i]
    out.append(line)
    if re.match(r"^\s*NQ SET 1", line):
        out.append(nq_g)
        i += 1
        if i < len(lines) and lines[i].strip() == "":
            i += 1
        continue
    if re.match(r"^\s*ES SET 1", line):
        out.append(es_g)
        i += 1
        if i < len(lines) and lines[i].strip() == "":
            i += 1
        continue
    if re.search(r"NQ SET 4", line):
        i += 1
        while i < len(lines) and lines[i].strip() != "" and not re.match(r"^\s*\S+ SET", lines[i]):
            i += 1
        out.append(nq_b)
        continue
    if re.search(r"ES SET 4", line):
        i += 1
        while i < len(lines) and lines[i].strip() != "" and not re.match(r"^\s*\S+ SET", lines[i]):
            i += 1
        out.append(es_b)
        continue
    i += 1

open(DOC, "w", encoding="utf-8").write("\n".join(out))
print("done", len(out), "lines")
