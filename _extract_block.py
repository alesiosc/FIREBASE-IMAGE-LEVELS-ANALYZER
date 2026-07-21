import json, sys
inp = sys.argv[1]; outp = sys.argv[2]
data = json.load(open(inp, encoding='utf-8'))
res = None
for d in data:
    if d.get('step') == 'capture':
        res = d.get('result')
if res is None:
    res = data[-1].get('result')
if isinstance(res, str) and res.startswith('{'):
    try:
        obj = json.loads(res)
        pre = obj.get('pre', '')
    except Exception:
        pre = res
else:
    pre = res or ''
open(outp, 'w', encoding='utf-8').write(pre)
print('WROTE', outp, 'len', len(pre))
