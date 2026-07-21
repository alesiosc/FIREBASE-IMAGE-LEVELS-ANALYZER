import json, time, websocket, urllib.request
PORT = 9230
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\levels_raw.txt"
def get_ws():
    with urllib.request.urlopen(f"http://localhost:{PORT}/json", timeout=5) as r:
        ts = json.loads(r.read().decode())
    for t in ts:
        if t.get("type")=="page" and "menthorq" in t.get("url",""):
            return t["webSocketDebuggerUrl"]
    return None
def recv_until(ws, msg_id, timeout=30):
    ws.settimeout(timeout)
    start = time.time()
    while time.time()-start < timeout:
        try:
            m = json.loads(ws.recv())
        except Exception:
            continue
        if m.get("id")==msg_id:
            return m
    return None
ws = websocket.create_connection(get_ws(), timeout=30)
ws.send(json.dumps({"id":1,"method":"Runtime.enable","params":{}})); recv_until(ws,1)
time.sleep(3)
expr = r"""
(function(){
  var out = {};
  out.title = document.title;
  out.url = location.href;
  out.bodyText = document.body ? document.body.innerText : '';
  var all = document.querySelectorAll('*');
  var candidates = [];
  all.forEach(function(el){
    var cls = (el.className && el.className.toString) ? el.className.toString() : '';
    var txt = (el.textContent||'').trim();
    if (/level|support|resistance|price|zone|liquidity/i.test(cls) && txt.length < 200 && txt.length > 0){
      candidates.push({tag: el.tagName, cls: cls.slice(0,80), text: txt.slice(0,120)});
    }
  });
  out.candidates = candidates.slice(0, 250);
  return out;
})()
"""
ws.send(json.dumps({"id":2,"method":"Runtime.evaluate","params":{"expression":expr,"returnByValue":True}}))
m = recv_until(ws, 2, timeout=30)
val = m.get("result",{}).get("result",{}).get("value") if m else None
ws.close()
with open(OUT,"w",encoding="utf-8") as f:
    if val:
        f.write("TITLE: "+str(val.get("title"))+"\n")
        f.write("URL: "+str(val.get("url"))+"\n\n")
        f.write("=== BODY TEXT (first 7000) ===\n")
        f.write(str(val.get("bodyText",""))[:7000])
        f.write("\n\n=== CANDIDATES ===\n")
        for c in val.get("candidates",[]):
            f.write(json.dumps(c)+"\n")
    else:
        f.write("NO VALUE / TIMEOUT: "+json.dumps(m)[:2000])
