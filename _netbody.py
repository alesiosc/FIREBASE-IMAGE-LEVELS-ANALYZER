import json, urllib.request, websocket, time, base64
OUT=r'C:\Users\Cameron\AppData\Local\Temp\opencode\gex_body.txt'
MAT=r'C:\Users\Cameron\AppData\Local\Temp\opencode\matrix_body.txt'
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
ts=get("http://localhost:9230/json")
t=next(x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url",""))
ws=websocket.create_connection(t["webSocketDebuggerUrl"], timeout=60)
ws.send(json.dumps({"id":1,"method":"Network.enable","params":{}}))
ws.send(json.dumps({"id":2,"method":"Page.enable","params":{}}))
ws.send(json.dumps({"id":3,"method":"Page.reload","params":{"ignoreCache":True}}))
pending={}
bodies={}
start=time.time()
while time.time()-start<15:
    try:
        ws.settimeout(2)
        m=json.loads(ws.recv())
    except Exception:
        continue
    meth=m.get("method")
    if meth=="Network.responseReceived":
        p=m["params"]; u=p.get("response",{}).get("url","")
        pending[p["requestId"]]=u
    elif meth=="Network.loadingFinished":
        rid=m["params"]["requestId"]
        u=pending.get(rid,"")
        if "gamma-insights/ESU2026/intraday" in u:
            try:
                ws.send(json.dumps({"id":900,"method":"Network.getResponseBody","params":{"requestId":rid}}))
                r=json.loads(ws.recv())
                bodies["gex"]=base64.b64decode(r["result"]["body"]).decode("utf-8","replace")
            except Exception as e:
                bodies["gex"]="ERR "+repr(e)
        elif "options/matrix/ESU2026" in u:
            try:
                ws.send(json.dumps({"id":901,"method":"Network.getResponseBody","params":{"requestId":rid}}))
                r=json.loads(ws.recv())
                bodies["matrix"]=base64.b64decode(r["result"]["body"]).decode("utf-8","replace")
            except Exception as e:
                bodies["matrix"]="ERR "+repr(e)
ws.close()
with open(OUT,"w",encoding="utf-8") as f:
    f.write(bodies.get("gex","NONE"))
with open(MAT,"w",encoding="utf-8") as f:
    f.write(bodies.get("matrix","NONE"))
print("gex_len",len(bodies.get("gex","")),"matrix_len",len(bodies.get("matrix","")))
