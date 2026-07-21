import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_open.txt"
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
            except Exception:
                continue
            if m.get("id") == rid:
                if "exceptionDetails" in m:
                    return {"exceptionDetails": m["exceptionDetails"]}
                return m.get("result", {})
        return {"exceptionDetails": {"text": "timeout waiting for id %d" % rid}}

    def evv(expr, rid):
        r = ev(expr, rid)
        if "exceptionDetails" in r:
            L("EXC: " + str(r["exceptionDetails"].get("text")) + " " + str(r["exceptionDetails"].get("exception", {}).get("description", ""))[:200]); return None
        return r.get("result", {}).get("value")

    def mouse(x, y):
        for typ, cc in (("mousePressed", 0), ("mouseReleased", 1)):
            ws.send(json.dumps({"id": 99, "method": "Input.dispatchMouseEvent",
                                "params": {"type": typ, "x": x, "y": y, "button": "left", "clickCount": cc}}))

    def coords_by_text(val, tagfilter=""):
        return evv("""(function(){
          var nodes=[...document.querySelectorAll('*')];
          var el=nodes.find(function(e){return e.children.length<=1 && (e.textContent||'').trim()===%s;});
          if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
        })()""" % (json.dumps(val)), 5)

    c = coords_by_text("Gamma Levels EOD")
    L("coords: " + str(c))
    if c:
        ws.send(json.dumps({"id": 98, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseMoved", "x": c["x"], "y": c["y"]}}))
        mouse(c["x"], c["y"])
    time.sleep(2.5)
    L("after click, snapshot: " + str(evv("""(function(){
      var labels=['Gamma Levels Intraday','Gamma Levels EOD','Blindspots','Blind Spots','Swing Levels','Swing Levels Intraday'];
      var hits=[...document.querySelectorAll('*')].filter(function(e){return e.children.length<=1 && labels.indexOf((e.textContent||'').trim())>-1;}).map(function(e){return (e.textContent||'').trim();});
      var items=[...document.querySelectorAll('[role=option],[data-slot=select-item]')].map(function(o){return (o.textContent||'').trim();});
      return JSON.stringify({hits:hits, items:items, listbox:!!document.querySelector('[role=listbox]'), content:!!document.querySelector('[data-slot=select-content]')});
    })()""", 6)))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
