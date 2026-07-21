import subprocess, sys, os
log = []
# Try pip install
try:
    r = subprocess.run([sys.executable, "-m", "pip", "install", "websocket-client"],
                       capture_output=True, text=True, timeout=60)
    log.append("PIP RC=" + str(r.returncode))
    log.append("STDOUT:\n" + r.stdout[-2000:])
    log.append("STDERR:\n" + r.stderr[-2000:])
except Exception as e:
    log.append("PIP EXC: " + repr(e))
with open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\piplog.txt", "w") as f:
    f.write("\n".join(log))
