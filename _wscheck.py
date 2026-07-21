import sys, os
out = []
try:
    import websocket
    out.append("websocket-client OK " + getattr(websocket, "__version__", "?"))
except Exception as e:
    out.append("NO websocket-client: " + repr(e))
try:
    import json
    out.append("json OK")
except Exception as e:
    out.append("json err " + repr(e))
with open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\wscheck.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
