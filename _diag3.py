import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag3.log"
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
    L("buttons: " + str(evv(ws, "[...document.querySelectorAll('button')].map(b=>b.textContent.trim()).filter(Boolean)", 9)))
    L("select-trigger: " + str(evv(ws, "(function(){var t=document.querySelector('[data-slot=select-trigger]');var s=t&&t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})()", 7)))
    L("pre now: " + str((evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent.slice(0,120):'NONE';})()", 12) or "")))
    # try clicking Gamma Levels EOD button then Search
    L("click Gamma Levels EOD: " + str(evv(ws, "(function(){var b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Gamma Levels EOD');if(!b)return 'no';b.click();return 'ok';})()", 20)))
    time.sleep(2)
    L("click Search: " + str(evv(ws, "(function(){var b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Search');if(!b)return 'no';b.click();return 'ok';})()", 21)))
    time.sleep(6)
    L("pre after gamma+search: " + str((evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent.slice(0,160):'NONE';})()", 22) or "")))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
