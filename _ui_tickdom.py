import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_tickdom.txt"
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
    L("dom: " + str(evv("""(function(){
      function info(e){ if(!e) return null; return {tag:e.tagName, slot:e.getAttribute('data-slot'), role:e.getAttribute('role'), cls:(e.className||'').toString().slice(0,50), txt:(e.textContent||'').trim().slice(0,30)}; }
      var nodes=[...document.querySelectorAll('*')];
      var el=nodes.find(function(e){return e.children.length<=1 && (e.textContent||'').trim()==='Select Tickers';});
      if(!el) return 'no-el';
      var chain=[]; var p=el; for(var i=0;i<5 && p;i++){chain.push(info(p)); p=p.parentElement;}
      var combos=[...document.querySelectorAll('[role=combobox]')].map(info);
      var dlg=[...document.querySelectorAll('[role=dialog]')].map(info);
      var tickerTabs=[...document.querySelectorAll('*')].filter(function(e){return /Tickers/.test(e.textContent||'') && e.children.length<=1;}).map(function(e){return (e.textContent||'').trim();});
      return JSON.stringify({chain:chain, combos:combos, dlg:dlg, tickerTabs:tickerTabs});
    })()""", 1))
    )
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
