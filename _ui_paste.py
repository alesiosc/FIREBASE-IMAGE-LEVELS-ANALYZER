import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_paste.txt"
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
    ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(4)
    JS_TAB = r'''
    (function(){
      var t=[].concat([].slice.call(document.querySelectorAll('[role=tab]'))).find(function(x){return (x.textContent||'').indexOf('Paste Tickers')>=0;});
      if(!t) return null;
      var r=t.getBoundingClientRect();
      return {x:r.x+r.width/2, y:r.y+r.height/2};
    })()
    '''
    c = evv(JS_TAB, 3)
    L("Paste Tickers tab at: " + str(c))
    if c:
        mouse(c["x"], c["y"]); time.sleep(1.8)
    JS_DUMP = r'''
    (function(){
      var panel=document.querySelector('[role=tabpanel]');
      if(!panel) return 'NO_PANEL';
      var tas=[].slice.call(panel.querySelectorAll('textarea')).map(function(t){return {ph:t.placeholder, val:t.value};});
      var inputs=[].slice.call(panel.querySelectorAll('input')).map(function(i){return {ph:i.placeholder, val:i.value};});
      var btns=[].slice.call(panel.querySelectorAll('button')).map(function(b){return (b.textContent||'').trim();}).filter(function(t){return t.length>0;});
      return JSON.stringify({tas:tas, inputs:inputs, btns:btns, text:panel.innerText.slice(0,400)});
    })()
    '''
    L("Paste panel: " + str(evv(JS_DUMP, 6)))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
