import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag2.log"
log = []
def L(s): log.append(str(s)); print(str(s))
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
def ev(ws, expr, rid):
    ws.send(json.dumps({"id": rid, "method": "Runtime.evaluate", "params": {"expression": expr, "returnByValue": True, "awaitPromise": True}}))
    end = time.time() + 20
    while time.time() < end:
        try:
            ws.settimeout(2); m = json.loads(ws.recv())
        except Exception: continue
        if m.get("id") == rid:
            if "exceptionDetails" in m: return {"exceptionDetails": m["exceptionDetails"]}
            return m.get("result", {})
    return {"exceptionDetails": {"text": "timeout"}}
def evv(ws, expr, rid):
    r = ev(ws, expr, rid)
    if "exceptionDetails" in r: L("EXC: "+str(r["exceptionDetails"].get("text"))); return None
    return r.get("result", {}).get("value")
try:
    ts = get("http://localhost:9230/json")
    pages = [t for t in ts if t.get("type")=="page" and t.get("url","").endswith("/en/levels")]
    L("levels pages: " + str([p["id"] for p in pages]))
    for p in pages:
        L("==== PAGE " + p["id"])
        ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
        L("pre exists: " + str(evv(ws, "!!document.querySelector('pre')", 11)))
        L("pre head: " + str((evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent.slice(0,200):'NONE';})()", 12) or "")))
        L("tickers area: " + str((evv(ws, "(function(){var els=[...document.querySelectorAll('*')].filter(e=>/NQU2026|ESU2026/.test(e.textContent||'')&&e.children.length<=2);return els.slice(0,3).map(e=>e.tagName+':'+e.textContent.trim().slice(0,40));})()", 13) or "")))
        ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
