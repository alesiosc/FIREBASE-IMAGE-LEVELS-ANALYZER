import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_tickopen.txt"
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
    JS_COORDS = r'''
    (function(){
      var b=[].concat([].slice.call(document.querySelectorAll('button'))).find(function(x){return (x.textContent||'').indexOf('Select Tickers')>=0;});
      if(!b) return null;
      var r=b.getBoundingClientRect();
      return {x:r.x+r.width/2, y:r.y+r.height/2};
    })()
    '''
    c = evv(JS_COORDS, 3)
    L("click Select Tickers at: " + str(c))
    if c:
        mouse(c["x"], c["y"]); time.sleep(2.5)
    JS_INSPECT = r'''
    (function(){
      var pc=document.querySelector('[data-slot=popover-content]');
      var found=[].concat([].slice.call(document.querySelectorAll('*'))).filter(function(e){return e.children.length<=1 && /^[\s]*(ES|NQ|SPX|QQQ|SPY|YM|RTY|MES|MNQ|MYM)[\s]*$/.test((e.textContent||''));});
      var items=found.map(function(e){var r=e.getBoundingClientRect(); return {t:(e.textContent||'').trim(), x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2)};});
      var btns=[].slice.call(document.querySelectorAll('button')).map(function(b){return (b.textContent||'').trim();}).filter(function(t){return t.length>0;});
      return JSON.stringify({popover: pc?true:false, nItems:items.length, items:items.slice(0,80), nBtns:btns.length, btns:btns.slice(0,40)});
    })()
    '''
    L("after click: " + str(evv(JS_INSPECT, 6)))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
