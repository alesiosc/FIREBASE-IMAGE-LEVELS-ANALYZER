import json, time, websocket, urllib.request
PORT = 9230
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\conn2.txt"
log = []
def get_ws():
    for _ in range(25):
        try:
            with urllib.request.urlopen(f"http://localhost:{PORT}/json", timeout=5) as r:
                ts = json.loads(r.read().decode())
            for t in ts:
                if t.get("type")=="page" and "menthorq" in t.get("url",""):
                    return t["webSocketDebuggerUrl"]
        except Exception:
            time.sleep(1)
    return None
ws_url = get_ws()
log.append("WS URL: " + str(ws_url))
if ws_url:
    try:
        ws = websocket.create_connection(ws_url, timeout=20)
        ws.send(json.dumps({"id":1,"method":"Runtime.evaluate","params":{"expression":"document.title","returnByValue":True}}))
        m = json.loads(ws.recv())
        ws.close()
        log.append("EVAL title: " + str(m.get("result",{}).get("result",{}).get("value")))
        log.append("EVAL raw keys: " + str(list(m.keys())))
    except Exception as e:
        log.append("EVAL FAIL: " + repr(e)[:200])
with open(OUT,"w",encoding="utf-8") as f:
    f.write("\n".join(log))
