import json, urllib.request, websocket, time, base64
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
ts=get("http://localhost:9230/json")
t=next(x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url",""))
ws=websocket.create_connection(t["webSocketDebuggerUrl"], timeout=60)
def send(o): ws.send(json.dumps(o))
def recv_id(want, timeout=10):
    end=time.time()+timeout
    while time.time()<end:
        try: ws.settimeout(2); m=json.loads(ws.recv())
        except Exception: continue
        if m.get("id")==want and "result" in m: return m
    return None
send({"id":1,"method":"Network.enable","params":{}})
send({"id":2,"method":"Page.enable","params":{}})
send({"id":3,"method":"Page.reload","params":{"ignoreCache":True}})
reqheaders={}; pending={}; bodies={}
targets=["gamma-insights/ESU2026/intraday","options/matrix/ESU2026","dealer-positioning/ESU2026","gamma-insights/ESU2026/expected-move"]
start=time.time()
while time.time()-start<18:
    try:
        ws.settimeout(2); m=json.loads(ws.recv())
    except Exception:
        continue
    meth=m.get("method")
    if meth=="Network.requestWillBeSent":
        p=m["params"]; u=p.get("request",{}).get("url","")
        if any(x in u for x in targets):
            reqheaders[u]=p.get("request",{}).get("headers",{})
    elif meth=="Network.responseReceived":
        p=m["params"]; pending[p["requestId"]]=p.get("response",{}).get("url","")
    elif meth=="Network.loadingFinished":
        rid=m["params"]["requestId"]; u=pending.get(rid,"")
        if any(x in u for x in targets):
            send({"id":900,"method":"Network.getResponseBody","params":{"requestId":rid}})
            r=recv_id(900)
            if r:
                b=r["result"].get("body","")
                try: b=base64.b64decode(b).decode("utf-8","replace")
                except Exception: pass
                bodies[u]=b
ws.close()
with open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\head.txt","w",encoding="utf-8") as f:
    f.write(json.dumps(reqheaders,indent=2,ensure_ascii=False))
for u,b in bodies.items():
    key=[x for x in targets if x in u][0].replace("/","_").replace("?","_")
    open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\%s_body.txt"%key,"w",encoding="utf-8").write(b)
print("headers",len(reqheaders),"bodies",len(bodies))
for u in bodies: print("BODY",u,len(bodies[u]))
