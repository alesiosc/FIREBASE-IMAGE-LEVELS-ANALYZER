import json, urllib.request, websocket, time, traceback, os
BASE = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2"
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_flowtest.txt"
log = []
def L(s): log.append(str(s))
try:
    def get(url):
        with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
    def js(name, **kw):
        p = os.path.join(BASE, name)
        s = open(p, encoding="utf-8").read()
        for k, v in kw.items():
            s = s.replace("__" + k.upper() + "__", v)
        return s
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
    P = lambda name, **kw: evv(js(name, **kw), 5)
    def coords_of(name, **kw):
        return P(name, **kw)
    def click_coords(c):
        if not c: L("NO COORDS"); return
        mouse(c["x"], c["y"]); time.sleep(0.6)

    ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(4.5)
    L("initial: " + str(P("js_dump_state.js")))
    # 1. click ESU2026 chip
    click_coords(coords_of("js_span_coords.js", text="ESU2026"))
    # 2. type NQU2026
    ws.send(json.dumps({"id": 50, "method": "Input.insertText", "params": {"text": "NQU2026"}}))
    time.sleep(1.8)
    L("after type NQU2026: " + str(P("js_dump_state.js")))
    # 3. click ESU2026 chip again -> open ticker popover
    click_coords(coords_of("js_span_coords.js", text="ESU2026"))
    time.sleep(1.8)
    items = P("js_popover_items.js")
    L("popover items: " + str(items))
    try:
        for it in json.loads(items):
            if it["t"] in ("ES", "NQ", "QQQ", "SPX", "SPY"):
                mouse(it["x"], it["y"]); time.sleep(0.4)
        L("clicked tickers ES,NQ,QQQ,SPX,SPY")
    except Exception as e:
        L("tick click err " + str(e))
    time.sleep(1.0)
    L("after choose tickers: " + str(P("js_dump_state.js")))
    # 4. click Select Tickers (text-muted-foreground) to load correct levels
    c = P("js_click_select_tickers.js")
    L("Select Tickers span: " + str(c))
    click_coords(c)
    time.sleep(2.5)
    L("after Select Tickers click: " + str(P("js_dump_state.js")))
    L("PRE: " + str(P("js_pre_text.js"))[:300])
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1500:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
