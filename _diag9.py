import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag9.log"
log = []
def L(s): log.append(str(s)); print(str(s))
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
def ev(ws, expr, rid):
    ws.send(json.dumps({"id": rid, "method": "Runtime.evaluate", "params": {"expression": expr, "returnByValue": True, "awaitPromise": True}}))
    end = time.time() + 20
    while time.time() < end:
        try:
            ws.settimeout(2); m = json.loads(ws.recv())
        except Exception: continue
        if m.get("id") == rid:
            if "exceptionDetails" in m: return {"exceptionDetails": m["exceptionDetails"]}
            return m.get("result", {})
    return {"exceptionDetails": {"text": "timeout"}}
def evv(ws, expr, rid):
    r = ev(ws, expr, rid)
    if "exceptionDetails" in r: L("EXC: "+str(r["exceptionDetails"].get("text"))); return None
    return r.get("result", {}).get("value")
try:
    ts = get("http://localhost:9230/json")
    p = next(t for t in ts if t.get("id","").startswith("E1A24A1A"))
    ws = websocket.create_connection(p["webSocketDebuggerUrl"], timeout=40)
    # serialize left column tree (col-span-3)
    tree = evv(ws, """(function(){
      var cols=[...document.querySelectorAll('div')].filter(d=>/col-span-8/.test(d.className||''));
      var left=cols.find(c=>(c.className||'').includes('lg:col-span-3'))||cols[0];
      function slim(n,d){
        if(d>4||!n||n.tagName==='SCRIPT') return '';
        var t=n.tagName.toLowerCase();
        var cls=n.getAttribute('class')?('.'+n.getAttribute('class').split(' ').slice(0,3).join('.')):'';
        var ph=n.getAttribute('placeholder')||'';
        var txt=(n.children.length===0 && n.textContent)?n.textContent.trim().slice(0,25):'';
        var role=n.getAttribute('role')||'';
        var line='  '.repeat(d)+'<'+t+cls+(role?('[role='+role+']'):'')+(ph?(' ph='+JSON.stringify(ph)):'')+(txt?(' '+JSON.stringify(txt)):''));
        var ch=[...n.children].map(c=>slim(c,d+1)).filter(Boolean);
        return [line].concat(ch).join('\\n');
      }
      return slim(left,0);
    })()""", 95)
    L("LEFT COLUMN TREE:\n"+str(tree))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
