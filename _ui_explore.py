import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_explore.txt"
log = []
def L(s): log.append(str(s))
try:
    def get(url):
        with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
    ts = get("http://localhost:9230/json")
    page = next((t for t in ts if t.get("type") == "page" and "menthorq" in t.get("url", "")), None)
    if not page:
        raise RuntimeError("no menthorq page; tabs=" + ", ".join(t.get("url", "?")[:50] for t in ts if t.get("type") == "page"))
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=40)

    def ev(expr, rid):
        ws.send(json.dumps({"id": rid, "method": "Runtime.evaluate", "params": {"expression": expr, "returnByValue": True, "awaitPromise": True}}))
        m = json.loads(ws.recv())
        return m.get("result", {})

    def evv(expr, rid):
        r = ev(expr, rid)
        if "exceptionDetails" in r:
            L("EXC: " + str(r.get("exceptionDetails", {}).get("text")))
            return None
        return r.get("result", {}).get("value")

    L("== initial ==")
    L(evv("""(function(){
      var tr=[...document.querySelectorAll('[data-slot=select-trigger]')].map(function(t){
        var s=t.querySelector('[data-slot=select-value]'); return (s?s.textContent.trim():'?');});
      var tick=!!([...document.querySelectorAll('*')].find(function(e){return e.children.length===0 && e.textContent.trim()==='Select Tickers';}));
      return JSON.stringify({triggers:tr, hasSelectTickers:tick, opts:document.querySelectorAll('[role=option],[data-slot=select-item]').length});
    })()""", 1))

    L("== click level-type trigger ==")
    L(evv("""(function(){
      var tr=[...document.querySelectorAll('[data-slot=select-trigger]')];
      var t=tr.find(function(el){var s=el.querySelector('[data-slot=select-value]');return s&&s.textContent.trim()==='Gamma Levels EOD';});
      if(!t) return 'no-trigger'; t.click(); return 'clicked';
    })()""", 2))
    time.sleep(1.5)
    L("== open menu options ==")
    L(evv("""(function(){
      var opts=[...document.querySelectorAll('[role=option],[data-slot=select-item], [role=listbox] [data-slot=select-item]')];
      return JSON.stringify(opts.map(function(o){return o.textContent.trim();}));
    })()""", 3))
    ws.send(json.dumps({"id": 50, "method": "Input.dispatchKeyEvent", "params": {"type": "keyDown", "key": "Escape", "windowsVirtualKeyCode": 27}}))
    ws.send(json.dumps({"id": 51, "method": "Input.dispatchKeyEvent", "params": {"type": "keyUp", "key": "Escape", "windowsVirtualKeyCode": 27}}))
    time.sleep(0.5)
    L("== Select Tickers element ==")
    L(evv("""(function(){
      var all=[...document.querySelectorAll('*')];
      var el=all.find(function(e){return e.children.length===0 && e.textContent.trim()==='Select Tickers';});
      if(!el) return 'no-span';
      var box=el.closest('[role=combobox],[data-slot=select-trigger],button,input,div');
      return JSON.stringify({tag:el.tagName, parentTag:(el.parentElement?el.parentElement.tagName:'?'), boxTag:box?box.tagName:'?', boxSlot:box?box.getAttribute('data-slot'):'?', boxRole:box?box.getAttribute('role'):'?'});
    })()""", 4))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
