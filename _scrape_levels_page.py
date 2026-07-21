import json, time, websocket, urllib.request
PORT = 9230
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\levels_page.txt"
def get_targets():
    with urllib.request.urlopen(f"http://localhost:{PORT}/json", timeout=5) as r:
        return json.loads(r.read().decode())
def recv_until(ws, msg_id, timeout=30):
    ws.settimeout(timeout); start=time.time()
    while time.time()-start < timeout:
        try: m=json.loads(ws.recv())
        except Exception: continue
        if m.get("id")==msg_id: return m
    return None
targets = get_targets()
levels_tabs = [t for t in targets if t.get("type")=="page" and "/en/levels" in t.get("url","")]
out=[]
out.append("LEVELS TABS: "+str([(t.get('url'),t.get('webSocketDebuggerUrl')) for t in levels_tabs]))
if not levels_tabs:
    with open(OUT,"w",encoding="utf-8") as f: f.write("NO /en/levels tab\n"+json.dumps(targets,indent=1)[:3000])
else:
    t = levels_tabs[0]
    ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=30)
    ws.send(json.dumps({"id":1,"method":"Runtime.enable","params":{}})); recv_until(ws,1)
    time.sleep(3)
    expr = r"""
    (function(){
      var o={}; o.title=document.title; o.url=location.href;
      o.body=document.body?document.body.innerText:'';
      return o;
    })()
    """
    ws.send(json.dumps({"id":2,"method":"Runtime.evaluate","params":{"expression":expr,"returnByValue":True}}))
    m=recv_until(ws,2,30); ws.close()
    val=m.get("result",{}).get("result",{}).get("value") if m else None
    out.append("TITLE: "+str(val.get("title") if val else None))
    out.append("URL: "+str(val.get("url") if val else None))
    out.append("BODY:\n"+(str(val.get("body",""))[:8000] if val else json.dumps(m)[:2000]))
    with open(OUT,"w",encoding="utf-8") as f: f.write("\n".join(out))
