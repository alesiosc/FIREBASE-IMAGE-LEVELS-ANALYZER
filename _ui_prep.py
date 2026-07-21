import json, urllib.request, subprocess, time, websocket
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\prep.txt"
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
log = []
try:
    ts = get("http://localhost:9230/json")
    log.append("http ok, targets=%d" % len(ts))
    page = next((t for t in ts if t.get("type") == "page" and "menthorq" in t.get("url", "")), None)
    if not page:
        log.append("NO menthorq page; tabs: " + ", ".join(t.get("url", "?")[:40] for t in ts if t.get("type") == "page"))
    else:
        log.append("menthorq tab: " + page.get("url"))
        try:
            ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=15)
            ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": "document.title", "returnByValue": True}}))
            m = json.loads(ws.recv())
            log.append("CDP title=" + str(m.get("result", {}).get("result", {}).get("value")))
            ws.close()
        except Exception as e:
            log.append("CDP FAIL: " + repr(e)[:160])
except Exception as e:
    log.append("HTTP FAIL: " + repr(e)[:160])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
