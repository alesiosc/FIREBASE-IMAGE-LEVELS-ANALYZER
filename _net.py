import json, urllib.request, websocket, time
OUT=r'C:\Users\Cameron\AppData\Local\Temp\opencode\net.txt'
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
ts=get("http://localhost:9230/json")
t=next(x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url",""))
ws=websocket.create_connection(t["webSocketDebuggerUrl"], timeout=40)
ws.send(json.dumps({"id":1,"method":"Network.enable","params":{}}))
ws.send(json.dumps({"id":2,"method":"Page.enable","params":{}}))
ws.send(json.dumps({"id":3,"method":"Page.reload","params":{"ignoreCache":True}}))
seen={}
start=time.time()
while time.time()-start<12:
    try:
        ws.settimeout(2)
        m=json.loads(ws.recv())
    except Exception:
        continue
    if m.get("method")=="Network.responseReceived":
        p=m["params"]; u=p.get("response",{}).get("url","")
        seen[p["requestId"]]=(u, p.get("response",{}).get("status"), p.get("response",{}).get("mimeType"))
ws.close()
rows=[]
for rid,(u,st,mt) in seen.items():
    rows.append("%s %s %s"%(st,mt,u))
rows.sort()
with open(OUT,"w",encoding="utf-8") as f:
    f.write("\n".join(rows))
print("count",len(rows))
