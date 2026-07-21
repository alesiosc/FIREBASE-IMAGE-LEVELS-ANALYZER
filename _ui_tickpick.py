import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_tickpick.txt"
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
        return {"exceptionDetails": {"text": "timeout"}}

    def evv(expr, rid):
        r = ev(expr, rid)
        if "exceptionDetails" in r:
            L("EXC: " + str(r["exceptionDetails"].get("text"))); return None
        return r.get("result", {}).get("value")

    def mouse(x, y):
        ws.send(json.dumps({"id": 98, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseMoved", "x": x, "y": y}}))
        ws.send(json.dumps({"id": 99, "method": "Input.dispatchMouseEvent", "params": {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 0}}))
        ws.send(json.dumps({"id": 100, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}}))

    def coords_text(val, tag=None):
        sel = ("e.tagName==='%s' && " % tag) if tag else ""
        return evv("""(function(){
          var nodes=[...document.querySelectorAll('*')];
          var el=nodes.find(function(e){return (%s e.children.length<=1) && (e.textContent||'').trim()===%s;});
          if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
        })()""" % (sel, json.dumps(val)), 5)

    tc = coords_text("Select Tickers")
    L("Select Tickers coords: " + str(tc))
    if tc:
        mouse(tc["x"], tc["y"]); time.sleep(2.5)
    L("after click dump: " + str(evv("""(function(){
      var inputs=[...document.querySelectorAll('input')].map(function(i){return {ph:i.placeholder, val:i.value};});
      var opts=[...document.querySelectorAll('[role=option],[data-slot=select-item],[role=menuitem]')].map(function(o){return (o.textContent||'').trim();});
      var tickBtns=[...document.querySelectorAll('*')].filter(function(e){return e.children.length<=1 && /^\\s*(ES|NQ|SPX|QQQ|SPY|YM|RTY|MES|MNQ|MYM)\\d?\\d?\\d?\\s*$/.test(e.textContent||'');}).map(function(e){return (e.textContent||'').trim();}).slice(0,60);
      var boxes=[...document.querySelectorAll('[role=checkbox],[type=checkbox]')].length;
      var dialog=!!document.querySelector('[role=dialog],[data-slot=select-content],[role=listbox]');
      return JSON.stringify({inputs:inputs, opts:opts.slice(0,40), tickBtns:tickBtns, checkboxes:boxes, dialog:dialog});
    })()""", 6))
    )
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
