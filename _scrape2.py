import json, sys, traceback, websocket, urllib.request

PORT = 9230
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\scrape2.txt"
log = []

def http_get_json(path):
    with urllib.request.urlopen(f"http://localhost:{PORT}{path}", timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))

def find_target():
    for t in http_get_json("/json"):
        if t.get("type") == "page" and "menthorq" in t.get("url", ""):
            return t
    return None

try:
    t = find_target()
    log.append("TARGET: " + str(t.get("url")))
    ws_url = t["webSocketDebuggerUrl"]
    ws = websocket.create_connection(ws_url, timeout=30)
    log.append("WS OPENED")
    ws.send(json.dumps({"id": 1, "method": "Runtime.enable", "params": {}}))
    log.append("ENABLE SENT, recv: " + ws.recv())
    expr = "({title: document.title, url: location.href, ready: document.readyState, tlen: (document.body?document.body.innerText.length:0)})"
    ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate",
                        "params": {"expression": expr, "returnByValue": True}}))
    raw = ws.recv()
    log.append("EVAL RAW: " + raw[:2000])
    ws.close()
except Exception as e:
    log.append("EXC: " + repr(e))
    log.append(traceback.format_exc())

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
