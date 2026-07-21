import json, urllib.request, websocket
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
ts=get("http://localhost:9230/json")
t=next(x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url",""))
ws=websocket.create_connection(t["webSocketDebuggerUrl"], timeout=30)
def ev(expr, rid):
    ws.send(json.dumps({"id":rid,"method":"Runtime.evaluate","params":{"expression":expr,"returnByValue":True}}))
    m=json.loads(ws.recv()); return m.get("result",{}).get("result",{}).get("value")
keys=ev("(function(){var o={};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);o[k]=(localStorage.getItem(k)||'').slice(0,50);}return o;})()",1)
sess=ev("(function(){try{return JSON.stringify(sessionStorage).slice(0,500);}catch(e){return 'ERR';}})()",2)
ws.close()
out={"localStorage_keys":keys,"sessionStorage_sample":sess}
open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\tokenstore.txt","w",encoding="utf-8").write(json.dumps(out,indent=2,ensure_ascii=False))
print("keys", list(keys.keys()) if keys else None)
