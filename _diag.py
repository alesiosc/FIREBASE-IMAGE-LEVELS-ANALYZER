import json, urllib.request, websocket, time, traceback
TARGET_PAGE = "26C59BFC"
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag.log"
log = []
def L(s): log.append(str(s)); print(str(s))
try:
    def get(url):
        with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
    ts = get("http://localhost:9230/json")
    L("pages: " + str([(t.get("id"), t.get("url")) for t in ts if t.get("type")=="page"]))
    page = next((t for t in ts if t.get("type")=="page" and t.get("url","").endswith("/en/levels")), None)
    if not page:
        page = next((t for t in ts if t.get("type")=="page" and "menthorq" in t.get("url","")), None)
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=40)
    def ev(expr, rid):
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
    def evv(expr, rid):
        r = ev(expr, rid)
        if "exceptionDetails" in r: L("EXC: "+str(r["exceptionDetails"].get("text"))); return None
        return r.get("result", {}).get("value")

    ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(10)
    L("trigger: " + str(evv("""(function(){var t=document.querySelector('[data-slot=select-trigger]');var s=t&&t.querySelector('[data-slot=select-value]');return s?s.textContent.trim():'?';})()""", 7)))
    L("buttons: " + str(evv("""[...document.querySelectorAll('button')].map(b=>b.textContent.trim()).filter(Boolean)""", 9)))
    L("options: " + str(evv("""[...document.querySelectorAll('[role=option],[data-slot=select-item]')].map(o=>o.textContent.trim())""", 10)))
    L("has pre: " + str(evv("""!!document.querySelector('pre')""", 11)))
    L("body text head: " + str((evv("""document.body.innerText.slice(0,400)""", 12) or "")))
    # click Search then wait and recheck pre
    L("click Search: " + str(evv("""(function(){var b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Search');if(!b)return 'no';b.click();return 'ok';})()""", 13)))
    time.sleep(8)
    L("after search has pre: " + str(evv("""!!document.querySelector('pre')""", 14)))
    L("after search pre head: " + str((evv("""(function(){var p=document.querySelector('pre');return p?p.textContent.slice(0,300):'NONE';})()""", 15) or "")))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
