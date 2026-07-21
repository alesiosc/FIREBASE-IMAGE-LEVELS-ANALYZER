h=open(r'C:\Users\Cameron\AppData\Local\Temp\opencode\html.txt',encoding='utf-8').read()
import re
out=[]
for kw in ['support','blind','swing','dealer','levels']:
    out.append("==== %s ===="%kw)
    for m in re.finditer(kw, h, re.I):
        s=max(0,m.start()-150); e=min(len(h),m.end()+200)
        snippet=re.sub(r'\s+',' ',h[s:e])
        out.append("... "+snippet+" ...")
        break
    # a few more
    cnt=0
    for m in re.finditer(kw, h, re.I):
        s=max(0,m.start()-60); e=min(len(h),m.end()+80)
        snippet=re.sub(r'\s+',' ',h[s:e])
        out.append("   + "+snippet)
        cnt+=1
        if cnt>=4: break
# look for embedded JSON/arrays of numbers and common data hooks
for pat in [r'__NEXT_DATA__', r'window\.__', r'"levels"', r'"strikes"', r'"gamma"', r'<svg', r'<canvas', r'application/json']:
    out.append("PAT %s -> %d"%(pat, len(re.findall(pat,h,re.I))))
with open(r'C:\Users\Cameron\AppData\Local\Temp\opencode\ctx.txt','w',encoding='utf-8') as f:
    f.write("\n".join(out))
