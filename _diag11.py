import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag11.log"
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
def click_text(ws, val, tag=None):
    sel = ("e.tagName==='%s' && " % tag) if tag else ""
    return evv(ws, """(function(){
      var nodes=[...document.querySelectorAll('*')];
      var el=nodes.find(function(e){return (%s e.children.length<=1) && (e.textContent||'').trim()===%s;});
      if(!el) return 'no'; el.click(); return 'ok';
    })()""" % (sel, json.dumps(val)), 80)
try:
    ts = get("http://localhost:9230/json")
    p = next(t for t in ts if t.get("id","").startswith("E1A24A1A"))
    ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
    L("click Paste Tickers: " + str(click_text(ws, "Paste Tickers")))
    time.sleep(1)
    L("paste panel inputs: " + str(evv(ws, "[...document.querySelectorAll('textarea,input')].map(i=>({ph:i.placeholder,tag:i.tagName,val:i.value}))", 81)))
    # set textarea value to NQU2026,ESU2026 and dispatch input
    L("set textarea: " + str(evv(ws, """(function(){
      var ta=document.querySelector('textarea'); if(!ta) return 'no-ta';
      var setter=Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype,'value').set;
      setter.call(ta,'NQU2026,ESU2026');
      ta.dispatchEvent(new Event('input',{bubbles:true}));
      return 'set';
    })()""", 82)))
    time.sleep(0.8)
    # look for Add button
    L("buttons in paste panel: " + str(evv(ws, """(function(){var panel=document.querySelector('[data-state=active][role=tabpanel]');return panel?[...panel.querySelectorAll('button')].map(b=>b.textContent.trim()):'no-panel';})()""", 83)))
    L("click Add: " + str(click_text(ws, "Add")))
    time.sleep(1)
    L("pre after add: " + str((evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent.slice(0,120):'NONE';})()", 84) or "")))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
