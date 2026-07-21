import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag8.log"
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
def click_opt(ws, text):
    return evv(ws, """(function(){var els=[...document.querySelectorAll('[role=option],[data-slot=select-item]')];var e=els.find(x=>x.textContent.trim()===%s);if(!e)return 'no';e.click();return 'ok';})()""" % json.dumps(text), 90)
def open_select(ws):
    return evv(ws, """(function(){var t=document.querySelector('[data-slot=select-trigger]');if(!t)return 'no';t.click();return 'ok';})()""", 91)
def trig(ws):
    return evv(ws, "(function(){var t=document.querySelector('[data-slot=select-trigger]');var s=t&&t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})()", 92)
def pre(ws):
    return evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent.slice(0,90):'NONE';})()", 93)
try:
    ts = get("http://localhost:9230/json")
    p = next(t for t in ts if t.get("id","").startswith("E1A24A1A"))
    ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
    # set type = Gamma Levels EOD first
    open_select(ws); time.sleep(1); click_opt(ws,"Gamma Levels EOD"); time.sleep(1)
    L("after set type: trig="+str(trig(ws))+" pre="+str(pre(ws)))
    # now try selecting ticker NQU2026 from the same select
    open_select(ws); time.sleep(1); r=click_opt(ws,"NQU2026"); time.sleep(1)
    L("click NQU2026: "+str(r)+" trig="+str(trig(ws))+" pre="+str(pre(ws)))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
