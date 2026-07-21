import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag4.log"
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
    ws.send(json.dumps({"id": 98, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseMoved", "x": x, "y": y}}))
    ws.send(json.dumps({"id": 99, "method": "Input.dispatchMouseEvent", "params": {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 0}}))
    ws.send(json.dumps({"id": 100, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}}))
def coords_text(ws, val, tag=None):
    sel = ("e.tagName==='%s' && " % tag) if tag else ""
    return evv(ws, """(function(){
      var nodes=[...document.querySelectorAll('*')];
      var el=nodes.find(function(e){return (%s e.children.length<=1) && (e.textContent||'').trim()===%s;});
      if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
    })()""" % (sel, json.dumps(val)), 5)
def coords_option(ws, text):
    return evv(ws, """(function(){
      var els=[...document.querySelectorAll('[role=option],[data-slot=select-item]')];
      var el=els.find(function(e){(e.textContent||'').trim()===%s;});
      if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
    })()""" % json.dumps(text), 6)
try:
    ts = get("http://localhost:9230/json")
    p = next(t for t in ts if t.get("id","").startswith("E1A24A1A"))
    ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
    # open type menu
    c = coords_text(ws, "Blindspots")
    if c: mouse(ws, c["x"], c["y"]); L("clicked type btn"); time.sleep(1.5)
    L("options after open: " + str(evv(ws, "[...document.querySelectorAll('[role=option],[data-slot=select-item]')].map(o=>o.textContent.trim())", 30)))
    oc = coords_option(ws, "Gamma Levels EOD")
    if oc: mouse(ws, oc["x"], oc["y"]); L("clicked Gamma Levels EOD"); time.sleep(1.5)
    else: L("no Gamma option found")
    L("trigger now: " + str(evv(ws, "(function(){var t=document.querySelector('[data-slot=select-trigger]');var s=t&&t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})()", 31)))
    L("click Search: " + str(evv(ws, "(function(){var b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Search');if(!b)return 'no';b.click();return 'ok';})()", 32)))
    time.sleep(6)
    L("pre after gamma: " + str((evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent.slice(0,200):'NONE';})()", 33) or "")))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
