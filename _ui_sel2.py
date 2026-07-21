import json, urllib.request, websocket, time, traceback, os
BASE = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2"
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_sel2.txt"
log = []
def L(s): log.append(str(s))
try:
    def get(url):
        with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
    def js(name):
        return open(os.path.join(BASE, name), encoding="utf-8").read()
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
    P = lambda name: evv(js(name), 5)
    def click_coords(c):
        if not c: L("NO COORDS"); return
        mouse(c["x"], c["y"]); time.sleep(0.6)

    ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(4.5)
    L("select-tickers .click(): " + str(evv(js("js_combobox_click.js"), 5)))
    time.sleep(1.0)
    L("popover before type: " + str(P("js_popover_probe.js")))
    ws.send(json.dumps({"id": 50, "method": "Input.insertText", "params": {"text": "NQU2026"}}))
    time.sleep(1.5)
    probe = P("js_popover_probe.js")
    L("popover after type NQU2026: " + str(probe))
    try:
        d = json.loads(probe)
        nq = next((o for o in d.get("opts", []) if "NQ" in o["t"]), None)
        if nq:
            click_coords(nq)
            L("clicked NQ in popover: " + str(nq))
        else:
            L("no NQ option in popover")
    except Exception as e:
        L("err " + str(e))
    time.sleep(1.0)
    L("popover after click: " + str(P("js_popover_probe.js")))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1500:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
