import json, urllib.request, websocket, re
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\html.txt"
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
ts = get("http://localhost:9230/json")
t = next(x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url",""))
ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=30)
def ev(expr, rid):
    ws.send(json.dumps({"id":rid,"method":"Runtime.evaluate","params":{"expression":expr,"returnByValue":True}}))
    m=json.loads(ws.recv()); return m.get("result",{}).get("result",{}).get("value")
html = ev("document.documentElement.outerHTML",1)
ws.close()
with open(OUT,"w",encoding="utf-8") as f:
    f.write(html or "")
print("len", len(html or ""))
# quick keyword presence
for kw in ["resistance","support","wall","blind","gamma wall","hvl","swing","put support","call resistance","zero gamma","dealer"]:
    c = (html or "").lower().count(kw)
    print(kw, c)
