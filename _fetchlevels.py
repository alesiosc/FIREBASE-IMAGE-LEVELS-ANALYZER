import json, requests
head=json.load(open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\head.txt",encoding="utf-8"))
tok=list(head.values())[0]["Authorization"]
H={"Authorization":tok,"Referer":"https://dashboard.menthorq.io/","User-Agent":"Mozilla/5.0","Content-Type":"application/json"}
base="https://gateway.menthorq.io/clickhouse-api/api/web/v1"
def fetch(c):
    r=requests.get("%s/%s"%(base,c),headers=H,timeout=15)
    return r.status_code, r.text
out={}
for c in ["gamma-levels/ESU2026/intraday","gamma-levels/ESU2026/eod","swing-levels/ESU2026",
          "blindspots/ESU2026/intraday","blindspots/ESU2026","gamma-levels/ESU2026/blindspots"]:
    sc,body=fetch(c)
    out[c]="%d len=%d"%(sc,len(body))
    open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\%s.txt"%c.replace("/","_"),"w",encoding="utf-8").write(body if sc==200 else "ERR")
for k,v in out.items(): print(k,"->",v)
