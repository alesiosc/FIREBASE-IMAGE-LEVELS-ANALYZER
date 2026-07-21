import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\diag6.log"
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
    # dump a chunk of HTML around the top controls (before the pre)
    html = evv(ws, """(function(){
      var pre=document.querySelector('pre');
      var root=pre?pre.parentElement:document.body;
      // walk up a few levels and serialize a compact view of tags+text for controls area
      var bar=document.querySelector('[data-slot=select-trigger]');
      var node=bar; var out=[];
      for(var k=0;k<4 && node;k++){ node=node.parentElement; }
      function slim(n,d){
        if(d>3||!n) return;
        var t=n.tagName.toLowerCase();
        var cls=n.getAttribute('class')?('.'+n.getAttribute('class').split(' ').slice(0,2).join('.')):'';
        var txt=(n.childNodes.length<=1 && n.textContent)?n.textContent.trim().slice(0,30):'';
        out.push('  '.repeat(d)+'<'+t+cls+'>'+(txt?' '+JSON.stringify(txt):''));
        for(var c of n.children) slim(c,d+1);
      }
      if(node) slim(node,0);
      return out.join('\\n');
    })()""", 60)
    L("HTML tree:\n" + str(html))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-1200:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
