import re

DOC = r"C:\Users\Cameron\Documents\new 1.txt"
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\paste_out.txt"

# Sections that go into the Discord paste. Everything else (GC/CL) is dropped
# but the layout of NQ/ES/YM (blank lines, whitespace lines, CRLF) is kept
# byte-for-byte.
INCLUDE = {"NQ", "ES", "YM"}

set4_re = re.compile(r"^\s*(\S+)\s+SET\s*4\s*-\s*BK")
set_re = re.compile(r"^\s*(\S+)\s+SET\s*(\d)")
base_re = re.compile(r"U\d{4}$")


def main():
    # Read raw and keep line endings so CRLF / blank / whitespace lines survive.
    text = open(DOC, encoding="utf-8", newline="").read()
    lines = text.splitlines(keepends=True)
    if not lines:
        lines = [""]

    out = []
    in_excluded = False
    skipped = []
    for line in lines:
        core = line.rstrip("\r\n")
        m = set4_re.match(core) or set_re.match(core)
        if m:
            tk = m.group(1).upper()
            base = base_re.sub("", tk)
            if base not in INCLUDE:
                in_excluded = True
                skipped.append(core)
                continue
            in_excluded = False
            out.append(line)  # keep NQ/ES/YM header verbatim, ending preserved
            continue
        if in_excluded:
            # body lines of a GC/CL block: skip them
            if core.strip() == "":
                # first blank after an excluded block stops skipping,
                # but keep the blank line so surrounding layout is intact
                in_excluded = False
                out.append(line)
            continue
        out.append(line)

    open(OUT, "w", encoding="utf-8", newline="").write("".join(out))
    print("written ->", OUT)
    if skipped:
        print("excluded from paste:", sorted(set(skipped)))


if __name__ == "__main__":
    main()
