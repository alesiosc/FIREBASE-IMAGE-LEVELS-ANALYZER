import json, requests
head=json.load(open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\head.txt",encoding="utf-8"))
tok=list(head.values())[0]["Authorization"]
H={"Authorization":tok,"Referer":"https://dashboard.menthorq.io/","User-Agent":"Mozilla/5.0","Content-Type":"application/json"}
base="https://gateway.menthorq.io/clickhouse-api/api/web/v1"
for name,url in [("gex","%s/gamma-insights/ESU2026/intraday"%base),
                 ("matrix","%s/options/matrix/ESU2026?frequency=intraday"%base),
                 ("dealer","%s/dealer-positioning/ESU2026"%base),
                 ("expmove","%s/gamma-insights/ESU2026/expected-move"%base)]:
    try:
        r=requests.get(url,headers=H,timeout=20)
        open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\%s_api.txt"%name,"w",encoding="utf-8").write(r.text)
        print(name,r.status_code,len(r.text))
    except Exception as e:
        print(name,"ERR",repr(e))
