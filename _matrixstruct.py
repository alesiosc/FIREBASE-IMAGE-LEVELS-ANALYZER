import json
d=json.load(open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\matrix_api.txt",encoding="utf-8"))
def w(s): open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\matrix_struct.txt","a",encoding="utf-8").write(s+"\n")
open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\matrix_struct.txt","w").close()
w("TOP KEYS: "+str(list(d.keys())))
for k in d:
    v=d[k]
    if isinstance(v,(dict,list)):
        w("  %s: %s len=%d"%(k,type(v).__name__,len(v)))
    else:
        w("  %s = %s"%(k,v))
w("EXPIRATIONS count=%d"%len(d["expirations"]))
exp=d["expirations"][0]
w("exp0 keys: "+str(list(exp.keys())))
for k in exp:
    v=exp[k]
    if isinstance(v,(dict,list)):
        w("  exp0.%s: %s len=%d"%(k,type(v).__name__,len(v)))
    else:
        w("  exp0.%s = %s"%(k,v))
# search whole doc for level-ish keys
s=json.dumps(d).lower()
for kw in ["strikes","levels","call_resistance","put_support","hvl","gamma_wall","blind","swing","zero_gamma","level_type"]:
    w("KW %s -> %d"%(kw,s.count(kw)))
# if strikes present in exp, show one
if "strikes" in exp and isinstance(exp["strikes"],list) and exp["strikes"]:
    w("strike[0] keys: "+str(list(exp["strikes"][0].keys())))
    w("strike[0]: "+json.dumps(exp["strikes"][0])[:400])
# check non-null call_resistance anywhere
for e in d["expirations"]:
    if e.get("call_resistance") or e.get("put_support") or e.get("hvl"):
        w("NONNULL exp %s cr=%s ps=%s hvl=%s"%(e["expiration_date"],e.get("call_resistance"),e.get("put_support"),e.get("hvl")))
