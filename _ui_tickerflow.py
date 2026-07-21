import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_tickerflow.txt"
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
    def mouse(x, y):
        ws.send(json.dumps({"id": 98, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseMoved", "x": x, "y": y}}))
        ws.send(json.dumps({"id": 99, "method": "Input.dispatchMouseEvent", "params": {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 0}}))
        ws.send(json.dumps({"id": 100, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}}))
    def span_coords(text):
        return evv(r'''(function(){
          var s=[].concat([].slice.call(document.querySelectorAll('span.text-sm.font-medium'))).find(function(x){return (x.textContent||'').trim()===%s;});
          if(!s) return null;
          var r=s.getBoundingClientRect();
          return {x:r.x+r.width/2, y:r.y+r.height/2};
        })()''' % json.dumps(text), 5)
    def dump_state(tag):
        L(tag + ": " + str(evv(r'''(function(){
          var chips=[].slice.call(document.querySelectorAll('span.text-sm.font-medium')).map(function(s){return (s.textContent||'').trim();});
          var inp=document.querySelector('input');
          var pc=document.querySelector('[data-slot=popover-content]');
          var popItems= pc? [].concat([].slice.call(pc.querySelectorAll('*'))).filter(function(e){return e.children.length<=1 && /^[\s]*(ES|NQ|SPX|QQQ|SPY|YM|RTY|MES|MNQ|MYM)[\s]*$/.test((e.textContent||''));}).map(function(e){var r=e.getBoundingClientRect();return {t:(e.textContent||'').trim(),x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2)};}):[];
          return JSON.stringify({chips:chips, inputVal: inp?inp.value:null, popover: !!pc, popItems: popItems.slice(0,40)});
        })()''', 7))
    ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(4.5)
    L("initial chips: " + str(evv(r'''([].slice.call(document.querySelectorAll('span.text-sm.font-medium')).map(function(s){return (s.textContent||'').trim();}))''', 2)))
    c = span_coords("ESU2026")
    L("ESU2026 span coords: " + str(c))
    if c:
        mouse(c["x"], c["y"]); time.sleep(1.0)
    ws.send(json.dumps({"id": 50, "method": "Input.insertText", "params": {"text": "NQU2026"}}))
    time.sleep(1.8)
    dump_state("after type NQU2026")
    c2 = span_coords("ESU2026")
    L("ESU2026 span coords (2nd): " + str(c2))
    if c2:
        mouse(c2["x"], c2["y"]); time.sleep(1.8)
    dump_state("after click ESU2026 again")
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1500:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
