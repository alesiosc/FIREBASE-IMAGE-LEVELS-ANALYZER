import json, sys, websocket, urllib.request

PORT = 9230
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\scrape1.txt"

def http_get_json(path):
    with urllib.request.urlopen(f"http://localhost:{PORT}{path}", timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))

def find_target():
    targets = http_get_json("/json")
    for t in targets:
        if t.get("type") == "page" and "menthorq" in t.get("url", ""):
            return t
    return None

def cdp_eval(ws_url, expr, timeout=30):
    ws = websocket.create_connection(ws_url, timeout=timeout)
    ws.send(json.dumps({"id": 1, "method": "Runtime.enable", "params": {}}))
    ws.recv()
    ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate",
                        "params": {"expression": expr, "returnByValue": True,
                                   "awaitPromise": True}}))
    while True:
        msg = json.loads(ws.recv())
        if msg.get("id") == 2:
            ws.close()
            return msg
        # ignore events

def main():
    t = find_target()
    if not t:
        with open(OUT, "w") as f:
            f.write("NO MENTHORQ TARGET\n")
        return
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("TARGET URL: " + t.get("url") + "\n")
        f.write("WS: " + t.get("webSocketDebuggerUrl") + "\n\n")
        # Grab title + visible text length + some structure
        expr = """
        (function(){
            var body = document.body;
            var txt = (body? body.innerText : '');
            // find elements that look like level rows
            var rows = [];
            document.querySelectorAll('*').forEach(function(el){
                var t = el.textContent || '';
            });
            return {
                title: document.title,
                url: location.href,
                textLen: txt.length,
                bodyTextSample: txt.slice(0, 4000),
                h1: Array.from(document.querySelectorAll('h1')).map(e=>e.innerText).slice(0,10),
                h2: Array.from(document.querySelectorAll('h2')).map(e=>e.innerText).slice(0,20),
                h3: Array.from(document.querySelectorAll('h3')).map(e=>e.innerText).slice(0,30)
            };
        })()
        """
        res = cdp_eval(t["webSocketDebuggerUrl"], expr)
        if "result" in res and "result" in res["result"]:
            val = res["result"]["result"].get("value")
            f.write(json.dumps(val, indent=2)[:8000])
        else:
            f.write("EVAL RESULT: " + json.dumps(res)[:4000])

if __name__ == "__main__":
    main()
