import json, requests
head=json.load(open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\head.txt",encoding="utf-8"))
tok=list(head.values())[0]["Authorization"]
H={"Authorization":tok,"Referer":"https://dashboard.menthorq.io/","User-Agent":"Mozilla/5.0","Content-Type":"application/json"}
base="https://gateway.menthorq.io/clickhouse-api/api/web/v1"
cands=["options/blindspots/ESU2026","gamma-insights/ESU2026/blindspots","blind-spots/ESU2026",
       "gamma-levels/ESU2026/intraday/blindspots","levels/ESU2026/blindspots","blindspots/ESU2026/intraday",
       "options/gamma-profile/ESU2026?frequency=intraday","gamma-profile/ESU2026","options/surface/ESU2026",
       "blindspots/ESU2026/eod","gamma-levels/ESU2026/eod"]
out=[]
for c in cands:
    try:
        r=requests.get("%s/%s"%(base,c),headers=H,timeout=15)
        out.append("%s -> %d len=%d %s"%(c,r.status_code,len(r.text),r.text[:100].replace("\n"," ")))
    except Exception as e:
        out.append("%s ERR %s"%(c,repr(e)[:80]))
open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\probe2.txt","w",encoding="utf-8").write("\n".join(out))
print("\n".join(out))
