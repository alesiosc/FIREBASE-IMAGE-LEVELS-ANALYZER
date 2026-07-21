import importlib, sys
out = []
for m in ["websocket", "websocket_client", "websockets", "requests", "playwright", "selenium"]:
    try:
        mod = importlib.import_module(m)
        out.append(f"{m}: OK {getattr(mod,'__version__','?')}")
    except Exception as e:
        out.append(f"{m}: MISSING")
with open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\pkgs.txt", "w") as f:
    f.write("\n".join(out))
