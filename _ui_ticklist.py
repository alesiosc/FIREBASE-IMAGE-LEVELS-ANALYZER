import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_ticklist.txt"
log = []
def L(s): log.append(str(s))
try:
    def get(url):
        with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
    ts = get("http://localhost:9230/json")
    page = next(t for t in ts if t.get("type") == "page" and "menthorq" in t.get("url", ""))
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=40)
    def ev(expr, rid):
        ws.send(json.dumps({"id": rid, "method": "Runtime.evaluate", "params": {"expression": expr, "returnByValue": True, "awaitPromise": True}}))
        end = time.time() + 15
        while time.time() < end:
            try:
                ws.settimeout(2); m = json.loads(ws.recv())
            except Exception: continue
            if m.get("id") == rid:
                if "exceptionDetails" in m: return {"exceptionDetails": m["exceptionDetails"]}
                return m.get("result", {})
        return {"exceptionDetails": {"text": "timeout"}}
    def evv(expr, rid):
        r = ev(expr, rid)
        if "exceptionDetails" in r: L("EXC: "+str(r["exceptionDetails"].get("text"))); return None
        return r.get("result", {}).get("value")
    ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(4)
    L("all popover-triggers: " + str(evv("""(function(){return JSON.stringify([...document.querySelectorAll('[data-slot=popover-trigger]')].map(function(b){return {t:(b.textContent||'').trim().slice(0,25), x:(function(){var r=b.getBoundingClientRect(); return Math.round(r.x+r.width/2);})(), y:(function(){var r=b.getBoundingClientRect(); return Math.round(r.y+r.height/2);})()};}));})()""", 2)))
    L("select-tickers btn: " + str(evv("""(function(){var all=[...document.querySelectorAll('button')]; var b=all.find(function(x){return (x.textContent||'').includes('Select Tickers');}); if(!b) return 'NONE'; var r=b.getBoundingClientRect(); return JSON.stringify({x:r.x+r.width/2, y:r.y+r.height/2, tag:b.tagName, slot:b.getAttribute('data-slot')});})()""", 3)))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
