import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag12.log"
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
def click_text(ws, val, tag=None):
    sel = ("e.tagName==='%s' && " % tag) if tag else ""
    return evv(ws, """(function(){
      var nodes=[...document.querySelectorAll('*')];
      var el=nodes.find(function(e){return (%s e.children.length<=1) && (e.textContent||'').trim()===%s;});
      if(!el) return 'no'; el.click(); return 'ok';
    })()""" % (sel, json.dumps(val)), 80)
def trig(ws):
    return evv(ws, "(function(){var t=document.querySelector('[data-slot=select-trigger]');var s=t&&t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})()", 92)
try:
    ts = get("http://localhost:9230/json")
    p = next(t for t in ts if t.get("id","").startswith("E1A24A1A"))
    ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
    L("current trig: " + str(trig(ws)))
    # ensure type = Gamma Levels EOD
    if trig(ws) != "Gamma Levels EOD":
        open_sel = evv(ws, "(function(){var t=document.querySelector('[data-slot=select-trigger]');t.click();return 'ok';})()", 91)
        time.sleep(1)
        evv(ws, """(function(){var els=[...document.querySelectorAll('[role=option],[data-slot=select-item]')];var e=els.find(x=>x.textContent.trim()==='Gamma Levels EOD');if(e)e.click();})()""", 90)
        time.sleep(1)
    L("trig now: " + str(trig(ws)))
    L("click Search: " + str(click_text(ws, "Search")))
    time.sleep(6)
    pre = evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent:'NONE';})()", 93)
    L("pre len: " + str(len(pre or "")))
    L("has NQ: " + str("$NQU2026" in (pre or "")) + " has ES: " + str("$ESU2026" in (pre or "")))
    L("pre head: " + str((pre or "")[:200]))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
