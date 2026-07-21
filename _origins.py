import json, websocket, urllib.request

PORT = 9230
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\origins.txt"
log = []

def get_target_ws():
    with urllib.request.urlopen(f"http://localhost:{PORT}/json", timeout=10) as r:
        targets = json.loads(r.read().decode("utf-8"))
    for t in targets:
        if t.get("type") == "page" and "menthorq" in t.get("url", ""):
            return t["webSocketDebuggerUrl"]
    return None

def try_origin(origin):
    ws_url = get_target_ws()
    try:
        if origin is None:
            ws = websocket.create_connection(ws_url, timeout=15)
        else:
            ws = websocket.create_connection(ws_url, timeout=15, origin=origin)
        ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate",
                            "params": {"expression": "1+1", "returnByValue": True}}))
        msg = json.loads(ws.recv())
        ws.close()
        return "OK -> " + str(msg.get("result", {}).get("result", {}).get("value"))
    except Exception as e:
        return "FAIL -> " + str(e)[:160]

for o in [None, "null", "http://127.0.0.1:9230", "http://localhost:9230",
          "devtools://devtools", "https://devtools.google.com", "*"]:
    log.append(f"origin={o!r}: " + try_origin(o))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
