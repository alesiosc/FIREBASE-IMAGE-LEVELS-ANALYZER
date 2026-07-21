import json, urllib.request
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ports.txt"
log=[]
for port in [9222, 9230]:
    try:
        with urllib.request.urlopen(f"http://localhost:{port}/json", timeout=5) as r:
            ts=json.loads(r.read().decode())
        log.append(f"=== PORT {port} ({len(ts)} targets) ===")
        for t in ts:
            log.append(f"  {t.get('type')} | {t.get('url')} | {t.get('title')}")
    except Exception as e:
        log.append(f"PORT {port} ERR: {e}")
with open(OUT,"w",encoding="utf-8") as f:
    f.write("\n".join(log))
