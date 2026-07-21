import json, urllib.request, websocket, requests, time
def get(url):
    with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
ts=get("http://localhost:9230/json")
t=next(x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url",""))
ws=websocket.create_connection(t["webSocketDebuggerUrl"], timeout=30)
ws.send(json.dumps({"id":1,"method":"Network.enable","params":{}}))
ws.send(json.dumps({"id":2,"method":"Network.getAllCookies","params":{}}))
cookies=None
start=time.time()
while time.time()-start<8:
    try:
        ws.settimeout(2); m=json.loads(ws.recv())
    except Exception:
        continue
    if m.get("id")==2:
        cookies=m["result"]["cookies"]; break
ws.close()
print("cookies", len(cookies) if cookies else 0)
s=requests.Session()
for c in (cookies or []):
    try:
        s.cookies.set(c["name"], c["value"], domain=c.get("domain"), path=c.get("path","/"))
    except Exception as e:
        print("cerr", e)
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
   "Referer":"https://dashboard.menthorq.io/en/levels","Origin":"https://dashboard.menthorq.io"}
base="https://gateway.menthorq.io/clickhouse-api/api/web/v1"
for name,url in [("gex","%s/gamma-insights/ESU2026/intraday"%base),
                 ("matrix","%s/options/matrix/ESU2026?frequency=intraday"%base),
                 ("dealer","%s/dealer-positioning/ESU2026"%base),
                 ("expmove","%s/gamma-insights/ESU2026/expected-move"%base)]:
    try:
        r=s.get(url,headers=H,timeout=20)
        open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\%s_api.txt"%name,"w",encoding="utf-8").write(r.text)
        print(name, r.status_code, len(r.text))
    except Exception as e:
        print(name,"ERR",repr(e))
