import subprocess, time, json, websocket, urllib.request, traceback

OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\relaunch.txt"
log = []
def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
    except Exception as e:
        return None
try:
    r = run('wmic process where "name=\'chrome.exe\'" get processid,commandline /format:csv')
    pids = []
    if r and r.stdout:
        for line in r.stdout.splitlines():
            if 'remote-debugging-port=9230' in line:
                pid = line.split(',')[-1].strip()
                if pid.isdigit():
                    pids.append(pid)
    log.append("found pids: "+str(pids))
    for pid in set(pids):
        run('taskkill /pid '+pid+' /t /f')
    log.append("killed, waiting")
    time.sleep(5)
    try:
        urllib.request.urlopen("http://localhost:9230/json/version", timeout=3)
        log.append("WARN port still up")
    except Exception:
        log.append("port free")
    exe = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    args = ['--remote-debugging-port=9230','--remote-allow-origins=*',
            '--user-data-dir=D:\MyPythonProjects_2\MQ_Liquidity_Summaries_v2b\mq_debug_profile',
            '--no-first-run','--disable-default-apps','--start-maximized','--new-window',
            'https://dashboard.menthorq.io/en/levels',
            'https://dashboard.menthorq.io/en/options/exposure?symbol=QQQ']
    try:
        subprocess.Popen([exe]+args, creationflags=0x00000200|0x00000008, close_fds=True)
        log.append("started")
    except Exception as e:
        log.append("start err: "+repr(e))
    time.sleep(7)
    try:
        with urllib.request.urlopen("http://localhost:9230/json", timeout=5) as rr:
            ts=json.loads(rr.read().decode())
        log.append("targets="+str(len(ts)))
        t=next((x for x in ts if x.get("type")=="page" and "menthorq" in x.get("url","")),None)
        log.append("tab="+str(t.get("url") if t else None))
        if t:
            try:
                ws=websocket.create_connection(t["webSocketDebuggerUrl"], timeout=15)
                ws.send(json.dumps({"id":1,"method":"Runtime.evaluate","params":{"expression":"document.title","returnByValue":True}}))
                m=json.loads(ws.recv()); ws.close()
                log.append("CDP OK title="+str(m.get("result",{}).get("result",{}).get("value")))
            except Exception as e:
                log.append("CDP FAIL: "+repr(e)[:160])
    except Exception as e:
        log.append("json err: "+repr(e)[:160])
except Exception as e:
    log.append("FATAL: "+repr(e))
    log.append(traceback.format_exc())
with open(OUT,"w",encoding="utf-8") as f:
    f.write("\n".join(log))
