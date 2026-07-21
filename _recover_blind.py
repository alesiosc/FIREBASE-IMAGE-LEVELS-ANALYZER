import re, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\blind_block.txt"
log = []
def L(s): log.append(str(s))
try:
    src = open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_ticker.txt", encoding="utf-8").read()
    syms = ["ESU2026", "NQU2026", "QQQ", "SPX", "SPY"]
    blocks = []
    for s in syms:
        m = re.search(r"\$" + re.escape(s) + r":\s*BL 1,.*?BL 10,\s*[\d.]+", src, re.S)
        if m:
            blocks.append(m.group(0))
            L("FOUND " + s)
        else:
            L("MISSING " + s)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(blocks) + "\n")
    L("saved blocks=" + str(len(blocks)))
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\recover_blind_log.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))
