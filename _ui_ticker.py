import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_ticker.txt"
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

    def coords_by_text(val, leaf=True):
        return evv("""(function(){
          var nodes=[...document.querySelectorAll('*')];
          var el=nodes.find(function(e){return (%s) && (e.textContent||'').trim()===%s;});
          if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
        })()""" % ("e.children.length<=1" if leaf else "true", json.dumps(val)), 5)

    def coords_option(text):
        return evv("""(function(){
          var els=[...document.querySelectorAll('[role=option],[data-slot=select-item]')];
          var el=els.find(function(e){(e.textContent||'').trim()===%s;}) || els.find(function(e){(e.textContent||'').trim().indexOf(%s)>-1;});
          if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
        })()""" % (json.dumps(text), json.dumps(text)), 6)

    def trigger_value():
        return evv("""(function(){
          var tr=[...document.querySelectorAll('[data-slot=select-trigger]')];
          var t=tr[0]; var s=t.querySelector('[data-slot=select-value]'); return s?s.textContent.trim():'?';
        })()""", 7)

    def open_and_select(triggerVal, optionText):
        c = coords_by_text(triggerVal)
        if not c: return "no-trigger:" + triggerVal
        mouse(c["x"], c["y"]); time.sleep(1.5)
        oc = coords_option(optionText)
        if not oc: return "no-option:" + optionText
        mouse(oc["x"], oc["y"]); time.sleep(1)
        return "ok"

    L("select level type: " + open_and_select("Gamma Levels EOD", "Gamma Levels EOD"))
    L("trigger value now: " + str(trigger_value()))

    # open Select Tickers
    tc = coords_by_text("Select Tickers")
    L("Select Tickers coords: " + str(tc))
    if tc:
        mouse(tc["x"], tc["y"]); time.sleep(2)
    L("ticker control dump: " + str(evv("""(function(){
      var inputs=[...document.querySelectorAll('input')].map(function(i){return {ph:i.placeholder, val:i.value, type:i.type};});
      var tickLike=[...document.querySelectorAll('*')].filter(function(e){return e.children.length<=1 && /\\b(ES|NQ|SPX|QQQ|SPY|YM|RTY|MES|MNQ|MYM)\\b/.test((e.textContent||'').trim());}).map(function(e){return (e.textContent||'').trim();}).slice(0,40);
      var listbox=!!document.querySelector('[role=listbox]');
      return JSON.stringify({inputs:inputs, tickLike:tickLike, listbox:listbox});
    })()""", 8))
    )
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
