import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag5.log"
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
def mouse(ws, x, y):
    for mid in (98,99,100):
        ws.send(json.dumps({"id": mid, "method": "Input.dispatchMouseEvent", "params": {"type": ("mouseMoved" if mid==98 else ("mousePressed" if mid==99 else "mouseReleased")), "x": x, "y": y, "button": "left", "clickCount": (0 if mid==99 else 1)}}))
def coords_text(ws, val, tag=None):
    sel = ("e.tagName==='%s' && " % tag) if tag else ""
    return evv(ws, """(function(){
      var nodes=[...document.querySelectorAll('*')];
      var el=nodes.find(function(e){return (%s e.children.length<=1) && (e.textContent||'').trim()===%s;});
      if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
    })()""" % (sel, json.dumps(val)), 5)
try:
    ts = get("http://localhost:9230/json")
    p = next(t for t in ts if t.get("id","").startswith("E1A24A1A"))
    ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
    # enumerate triggers
    L("triggers: " + str(evv(ws, "[...document.querySelectorAll('[data-slot=select-trigger]')].map(t=>{var s=t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})", 40)))
    # for each trigger, click and list options, then click elsewhere to close
    trigs = evv(ws, "[...document.querySelectorAll('[data-slot=select-trigger]')].map(t=>{var s=t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})", 41)
    for idx, tv in enumerate(trigs):
        c = coords_text(ws, tv)
        if not c: L("no coords for "+tv); continue
        mouse(ws, c["x"], c["y"]); time.sleep(1.2)
        opts = evv(ws, "[...document.querySelectorAll('[role=option],[data-slot=select-item]')].map(o=>o.textContent.trim()).filter(Boolean)", 50+idx)
        L("trigger[%d]=%s options=%s" % (idx, tv, (opts or [])[:12]))
        # close by pressing Escape
        ws.send(json.dumps({"id": 80, "method": "Input.dispatchKeyEvent", "params": {"type": "keyDown", "key": "Escape", "windowsVirtualKeyCode": 27}}))
        ws.send(json.dumps({"id": 81, "method": "Input.dispatchKeyEvent", "params": {"type": "keyUp", "key": "Escape", "windowsVirtualKeyCode": 27}}))
        time.sleep(0.6)
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
