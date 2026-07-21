import json, time, websocket, urllib.request
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\cdpcheck.txt"
log=[]
try:
    with urllib.request.urlopen("http://localhost:9230/json/version", timeout=5) as r:
        v=json.loads(r.read().decode()); log.append("VERSION OK: "+v.get("Browser",""))
    with urllib.request.urlopen("http://localhost:9230/json", timeout=5) as r:
        ts=json.loads(r.read().decode())
    log.append("targets="+str(len(ts)))
    t=next((x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url","")),None)
    log.append("menthorq tab: "+str(t.get("url") if t else None))
    if t:
        try:
            ws=websocket.create_connection(t["webSocketDebuggerUrl"], timeout=15)
            ws.send(json.dumps({"id":1,"method":"Runtime.evaluate","params":{"expression":"document.title","returnByValue":True}}))
            m=json.loads(ws.recv()); ws.close()
            log.append("CDP EVAL OK: "+str(m.get("result",{}).get("result",{}).get("value")))
        except Exception as e:
            log.append("CDP EVAL FAIL: "+repr(e)[:160])
except Exception as e:
    log.append("ERR: "+repr(e)[:200])
with open(OUT,"w",encoding="utf-8") as f:
    f.write("\n".join(log))
