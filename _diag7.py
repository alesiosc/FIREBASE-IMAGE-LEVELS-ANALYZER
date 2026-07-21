import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag7.log"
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
try:
    ts = get("http://localhost:9230/json")
    p = next(t for t in ts if t.get("id","").startswith("E1A24A1A"))
    ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
    # JS-click each select-trigger and list options
    res = evv(ws, """(function(){
      var out=[];
      var trigs=[...document.querySelectorAll('[data-slot=select-trigger]')];
      for(var i=0;i<trigs.length;i++){
        var tr=trigs[i];
        var val=(tr.querySelector('[data-slot=select-value]')||{}).textContent||'?';
        tr.click();
        // wait a tick
      }
      return 'clicked '+trigs.length;
    })()""", 70)
    L("click result: " + str(res))
    time.sleep(1.5)
    L("options: " + str(evv(ws, "[...document.querySelectorAll('[role=option],[data-slot=select-item]')].map(o=>o.textContent.trim()).filter(Boolean)", 71)))
    # try to click Gamma Levels EOD option via JS
    g = evv(ws, """(function(){var els=[...document.querySelectorAll('[role=option],[data-slot=select-item]')];var e=els.find(x=>x.textContent.trim()==='Gamma Levels EOD');if(!e)return 'no-opt';e.click();return 'clicked';})()""", 72)
    L("gamma click: " + str(g))
    time.sleep(1)
    L("trigger now: " + str(evv(ws, "(function(){var t=document.querySelector('[data-slot=select-trigger]');var s=t&&t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})()", 73)))
    # click Search
    L("search: " + str(evv(ws, "(function(){var b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Search');if(!b)return 'no';b.click();return 'ok';})()", 74)))
    time.sleep(6)
    L("pre after gamma: " + str((evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent.slice(0,200):'NONE';})()", 75) or "")))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
