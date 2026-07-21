h=open(r'C:\Users\Cameron\AppData\Local\Temp\opencode\html.txt',encoding='utf-8').read()
low=h.lower()
with open(r'C:\Users\Cameron\AppData\Local\Temp\opencode\kwhtml.txt','w') as f:
    f.write("LEN %d\n"%len(h))
    for k in ['resistance','support','wall','blind','gamma wall','hvl','swing','put support','call resistance','zero gamma','dealer','levels','strike']:
        f.write("%s %d\n"%(k,low.count(k)))
