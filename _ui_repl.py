import json, sys, urllib.request, websocket, time, os

BASE = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2"

def main():
    steps = json.load(sys.stdin)
    if isinstance(steps, dict):
        steps = [steps]
    ts = json.loads(urllib.request.urlopen("http://localhost:9230/json", timeout=5).read())
    pages = [t for t in ts if t.get("type") == "page" and "menthorq" in t.get("url", "")]
    idx = int(os.environ.get("PAGE_IDX", "0"))
    ws = websocket.create_connection(pages[idx]["webSocketDebuggerUrl"], timeout=40)
    rid = [0]

    def ev(expr, awaitP=False):
        rid[0] += 1
        ws.send(json.dumps({"id": rid[0], "method": "Runtime.evaluate",
                             "params": {"expression": expr, "returnByValue": True, "awaitPromise": awaitP}}))
        end = time.time() + 15
        while time.time() < end:
            try:
                ws.settimeout(2); m = json.loads(ws.recv())
            except Exception:
                continue
            if m.get("id") == rid[0]:
                return m
        return {"id": rid[0], "timeout": True}

    def val(m):
        if m.get("timeout"):
            return "TIMEOUT"
        if "exceptionDetails" in m:
            return {"__exc": m["exceptionDetails"].get("text")}
        r = m.get("result", {})
        if isinstance(r, dict) and "result" in r:
            r = r["result"]
        v = r.get("value") if isinstance(r, dict) else None
        if v is None and isinstance(r, dict) and r.get("type") not in (None, "undefined", "null"):
            return {"__rawtype": r.get("type"), "subtype": r.get("subtype")}
        return v

    out = []
    if os.environ.get("DEBUG"):
        rid[0] += 1
        ws.send(json.dumps({"id": rid[0], "method": "Runtime.evaluate",
                            "params": {"expression": "1+1", "returnByValue": True}}))
        raw = []
        end = time.time() + 8
        while time.time() < end:
            try:
                ws.settimeout(2); m = json.loads(ws.recv())
            except Exception:
                continue
            raw.append(m)
        print("RAW:", json.dumps(raw, ensure_ascii=False)[:3000])
        ws.close()
        return
    for s in steps:
        if "js" in s:
            expr = s["js"]
            if s.get("file"):
                expr = open(os.path.join(BASE, expr), encoding="utf-8").read()
            out.append({"step": s.get("tag", "js"), "result": val(ev(expr, s.get("await", False)))})
        elif "text" in s:
            ws.send(json.dumps({"id": 999, "method": "Input.insertText", "params": {"text": s["text"]}}))
            time.sleep(s.get("sleep", 1.0))
            out.append({"step": "text:" + s["text"], "result": "sent"})
        elif "click" in s:
            x, y = s["click"]
            for t_, p in [("mouseMoved", {}), ("mousePressed", {"button": "left", "clickCount": 0}),
                          ("mouseReleased", {"button": "left", "clickCount": 1})]:
                ws.send(json.dumps({"id": 998, "method": "Input.dispatchMouseEvent",
                                    "params": {"type": t_, "x": x, "y": y, **p}}))
            time.sleep(s.get("sleep", 0.8))
            out.append({"step": "click", "result": [x, y]})
        elif "key" in s:
            ws.send(json.dumps({"id": 997, "method": "Input.dispatchKeyEvent",
                                "params": {"type": "keyDown", "key": s["key"], "keyIdentifier": s["key"]}}))
            time.sleep(s.get("sleep", 0.5))
            out.append({"step": "key:" + s["key"], "result": "sent"})
        elif "combo" in s:
            mods = s.get("modifiers", 0)
            key = s["combo"]
            for phase in ("keyDown", "keyUp"):
                ws.send(json.dumps({"id": 996, "method": "Input.dispatchKeyEvent",
                                    "params": {"type": phase, "key": key, "modifiers": mods}}))
                time.sleep(0.05)
            time.sleep(s.get("sleep", 0.3))
            out.append({"step": "combo:" + key, "result": "sent"})
        elif "nav" in s:
            ws.send(json.dumps({"id": 995, "method": "Page.navigate", "params": {"url": s["nav"]}}))
            time.sleep(s.get("sleep", 4.5))
            out.append({"step": "nav", "result": s["nav"]})
    ws.close()
    out_path = os.environ.get("REPL_OUT", r"C:\Users\Cameron\AppData\Local\Temp\opencode\repl_out.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json.dumps(out, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        out_path = os.environ.get("REPL_OUT", r"C:\Users\Cameron\AppData\Local\Temp\opencode\repl_out.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("FATAL: " + traceback.format_exc())
