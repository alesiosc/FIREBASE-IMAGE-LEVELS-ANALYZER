import json, urllib.request, websocket, time, traceback
OUT = r"C:\Users\Cameron\AppData\Local\Temp\opencode\ui_capture2.txt"
log = []
def L(s): log.append(str(s))
try:
    def get(url):
        with urllib.request.urlopen(url, timeout=5) as r: return json.loads(r.read().decode())
    ts = get("http://localhost:9230/json")
    page = next(t for t in ts if t.get("type") == "page" and "menthorq" in t.get("url", ""))
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=40)
    ws.send(json.dumps({"id": 0, "method": "Page.enable", "params": {}}))

    def ev(expr, rid):
        ws.send(json.dumps({"id": rid, "method": "Runtime.evaluate", "params": {"expression": expr, "returnByValue": True, "awaitPromise": True}}))
        end = time.time() + 15
        while time.time() < end:
            try:
                ws.settimeout(2); m = json.loads(ws.recv())
            except Exception:
                continue
            if m.get("id") == rid:
                if "exceptionDetails" in m:
                    return {"exceptionDetails": m["exceptionDetails"]}
                return m.get("result", {})
        return {"exceptionDetails": {"text": "timeout"}}

    def evv(expr, rid):
        r = ev(expr, rid)
        if "exceptionDetails" in r:
            L("EXC: " + str(r["exceptionDetails"].get("text"))); return None
        return r.get("result", {}).get("value")

    def mouse(x, y):
        ws.send(json.dumps({"id": 98, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseMoved", "x": x, "y": y}}))
        ws.send(json.dumps({"id": 99, "method": "Input.dispatchMouseEvent", "params": {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 0}}))
        ws.send(json.dumps({"id": 100, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}}))

    def coords_text(val, tag=None):
        sel = ("e.tagName==='%s' && " % tag) if tag else ""
        return evv("""(function(){
          var nodes=[...document.querySelectorAll('*')];
          var el=nodes.find(function(e){return (%s e.children.length<=1) && (e.textContent||'').trim()===%s;});
          if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
        })()""" % (sel, json.dumps(val)), 5)

    def coords_option(text):
        return evv("""(function(){
          var els=[...document.querySelectorAll('[role=option],[data-slot=select-item]')];
          var el=els.find(function(e){(e.textContent||'').trim()===%s;});
          if(!el) return null; var r=el.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2};
        })()""" % json.dumps(text), 6)

    def trigger_value():
        return evv("""(function(){
          var t=document.querySelector('[data-slot=select-trigger]'); var s=t&&t.querySelector('[data-slot=select-value]'); return s?s.textContent.trim():'?';
        })()""", 7)

    def pre_text():
        return evv("""(function(){var p=document.querySelector('pre'); return p?p.textContent:'NO_PRE';})()""", 8)

    def click_button(text):
        c = coords_text(text, "BUTTON")
        if not c: return "no-button:" + text
        mouse(c["x"], c["y"]); return "ok"

    def select_type(target):
        for attempt in range(3):
            cur = trigger_value()
            if cur == target:
                return "already:" + target
            c = coords_text(cur or target)
            if c: mouse(c["x"], c["y"]); time.sleep(1.5)
            oc = coords_option(target)
            if oc: mouse(oc["x"], oc["y"]); time.sleep(1.2)
            if trigger_value() == target:
                return "ok"
        return "FAILED target=" + target + " cur=" + str(trigger_value())

    # reload for clean state
    ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(6)
    L("after reload trigger: " + str(trigger_value()))

    # GAMMA LEVELS EOD
    L("select EOD: " + select_type("Gamma Levels EOD"))
    L("click Search: " + click_button("Search"))
    time.sleep(4)
    gamma = pre_text()
    open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\gamma_block.txt", "w", encoding="utf-8").write(gamma or "")
    L("gamma len: " + str(len(gamma or "")) + " head: " + str((gamma or "")[:80]))

    # BLINDSPOTS
    L("select Blindspots: " + select_type("Blindspots"))
    L("click Search: " + click_button("Search"))
    time.sleep(4)
    blind = pre_text()
    open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\blind_block.txt", "w", encoding="utf-8").write(blind or "")
    L("blind len: " + str(len(blind or "")) + " head: " + str((blind or "")[:80]))
    ws.close()
except Exception:
    L("FATAL " + traceback.format_exc()[-800:])
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
