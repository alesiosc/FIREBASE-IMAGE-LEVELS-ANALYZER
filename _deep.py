import json, urllib.request, websocket
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\deep.txt"
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
ts = get("http://localhost:9230/json")
t = next(x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url",""))
ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=30)
out = {}
def ev(expr, rid):
    ws.send(json.dumps({"id":rid,"method":"Runtime.evaluate","params":{"expression":expr,"returnByValue":True}}))
    m=json.loads(ws.recv()); return m.get("result",{}).get("result",{}).get("value")
out["url"]=ev("location.href",1)
out["title"]=ev("document.title",2)
out["innerText"]=ev("document.body.innerText",3)
# structural scan: elements containing price-like tokens + known labels
scan = """
(function(){
  var labels=['CALL','PUT','WALL','HVL','BLIND','SWING','RESIST','SUPPORT','GAMMA','ZONE','LEVEL'];
  var res=[];
  var all=document.querySelectorAll('*');
  for(var i=0;i<all.length;i++){
    var el=all[i];
    if(el.children.length>0) continue;
    var txt=(el.innerText||'').trim();
    if(!txt) continue;
    var up=txt.toUpperCase();
    var hit=labels.filter(function(l){return up.indexOf(l)>-1;});
    if(hit.length && txt.length<120 && /\d/.test(txt)){
      res.push({tag:el.tagName, cls:el.className, txt:txt, hit:hit});
    }
  }
  return res.slice(0,120);
})()
"""
out["scan"]=ev(scan,4)
ws.close()
with open(OUT,"w",encoding="utf-8") as f:
    f.write(json.dumps(out,indent=2,ensure_ascii=False))
