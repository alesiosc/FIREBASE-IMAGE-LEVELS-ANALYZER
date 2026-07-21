import json, urllib.request, websocket, time, traceback

BASE = r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2"
TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
OUT = TMP + r"\fresh_capture.log"
log = []


def L(s):
    log.append(str(s))
    print(str(s))


def get(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return json.loads(r.read().decode())


def ev(ws, expr, rid):
    ws.send(json.dumps({"id": rid, "method": "Runtime.evaluate",
                        "params": {"expression": expr, "returnByValue": True, "awaitPromise": True}}))
    end = time.time() + 20
    while time.time() < end:
        try:
            ws.settimeout(2)
            m = json.loads(ws.recv())
        except Exception:
            continue
        if m.get("id") == rid:
            if "exceptionDetails" in m:
                return {"exceptionDetails": m["exceptionDetails"]}
            return m.get("result", {})
    return {"exceptionDetails": {"text": "timeout"}}


def evv(ws, expr, rid):
    r = ev(ws, expr, rid)
    if "exceptionDetails" in r:
        L("EXC: " + str(r["exceptionDetails"].get("text")))
        return None
    return r.get("result", {}).get("value")


def click_text(ws, val):
    return evv(ws, """(function(){
      var nodes=[].slice.call(document.querySelectorAll('*'));
      var el=nodes.find(function(e){return e.children.length<=1 && (e.textContent||'').trim()===%s;});
      if(!el) return 'no'; el.click(); return 'ok';
    })()""" % json.dumps(val), 80)


def mouse(ws, x, y):
    ws.send(json.dumps({"id": 605, "method": "Input.dispatchMouseEvent",
                        "params": {"type": "mouseMoved", "x": x, "y": y}}))
    for t in ['mousePressed', 'mouseReleased']:
        ws.send(json.dumps({"id": 606, "method": "Input.dispatchMouseEvent",
                            "params": {"type": t, "x": x, "y": y, "button": "left", "clickCount": 1}}))
    time.sleep(0.6)


def get_rect(ws, sel, rid):
    return evv(ws, """(function(){var s=document.querySelector(%s);if(!s)return null;var b=s.getBoundingClientRect();return JSON.stringify({x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)});})()""" % json.dumps(sel), rid)


def escape(ws):
    ws.send(json.dumps({"id": 607, "method": "Input.dispatchKeyEvent",
                        "params": {"type": "keyDown", "key": "Escape", "windowsVirtualKeyCode": 27}}))
    time.sleep(0.6)


def set_primary(ws, sym):
    # click the top span (primary ticker) -> "Symbol or full name" search -> type -> pick contract button
    fsym = fmt(sym).upper()
    rect = get_rect(ws, 'span.text-sm.font-medium', 711)
    if not rect:
        L("set_primary: no span")
        return
    r = json.loads(rect)
    mouse(ws, r["x"] + r["w"] // 2, r["y"] + r["h"] // 2)
    # wait for the "Symbol or full name" input to appear
    inp = None
    for _ in range(10):
        inp = evv(ws, """(function(){return [].slice.call(document.querySelectorAll('input')).some(function(i){var p=(i.placeholder||'').toLowerCase();return p.indexOf('symbol')>=0||p.indexOf('name')>=0;});})()""", 712)
        if inp:
            break
        time.sleep(0.4)
    if not inp:
        L("set_primary %s: no symbol input" % sym)
        return
    evv(ws, """(function(q){var ins=[].slice.call(document.querySelectorAll('input'));var i=ins.find(function(x){var p=(x.placeholder||'').toLowerCase();return p.indexOf('symbol')>=0||p.indexOf('name')>=0;});if(!i)return;var set=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;set.call(i,q);i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}));})""" + "(" + json.dumps(sym) + ")", 713)
    L("set_primary type %s: ok" % sym)
    time.sleep(2.0)
    # contract results render as <button>, e.g. "NQU2026 Exp Sep 18, 2026"
    picked = evv(ws, """(function(fs){var bs=[].slice.call(document.querySelectorAll('button'));var e=bs.find(function(x){return (x.textContent||'').toUpperCase().indexOf(fs)>=0;});if(!e){return 'no-opt';}e.click();return 'js-click:'+(e.textContent||'').trim().slice(0,30);})""" + "(" + json.dumps(fsym) + ")", 714)
    L("set_primary pick %s: %s" % (sym, picked))
    time.sleep(1.5)
    txt = evv(ws, "(function(){var s=document.querySelector('span.text-sm.font-medium');return s?s.textContent.trim():'?';})()", 715)
    if str(picked).startswith('no-opt') or (sym.upper() not in (txt or '').upper()):
        # try real mouse click on the contract button
        if not str(picked).startswith('no-opt'):
            rb = evv(ws, """(function(fs){var bs=[].slice.call(document.querySelectorAll('button'));var e=bs.find(function(x){return (x.textContent||'').toUpperCase().indexOf(fs)>=0;});if(!e)return null;var b=e.getBoundingClientRect();return JSON.stringify({x:Math.round(b.x+b.width/2),y:Math.round(b.y+b.height/2)});})""" + "(" + json.dumps(fsym) + ")", 716)
            if rb:
                rr = json.loads(rb)
                mouse(ws, rr["x"], rr["y"])
                time.sleep(1.2)
        else:
            escape(ws)
        txt = evv(ws, "(function(){var s=document.querySelector('span.text-sm.font-medium');return s?s.textContent.trim():'?';})()", 715)
        if (sym.upper() not in (txt or '').upper()):
            L("  WARN: %s primary not set (span=%s). Section data still captured via basket." % (sym, txt))
            escape(ws)
            return
    escape(ws)
    time.sleep(0.6)
    txt = evv(ws, "(function(){var s=document.querySelector('span.text-sm.font-medium');return s?s.textContent.trim():'?';})()", 715)
    L("  span now: " + str(txt))


FUTURES = {"NQ", "ES", "YM", "RTY", "GC", "CL"}


def fmt(t):
    t = t.strip().upper()
    return t + "U2026" if t in FUTURES else t


SECTIONS = [
    {"key": "NQ", "primary": "NQ", "basket": ["NQ", "ES", "SPX", "QQQ", "SPY"], "types": ["gamma", "blind"]},
    {"key": "ES", "primary": "ES", "basket": ["NQ", "ES", "SPX", "QQQ", "SPY"], "types": ["gamma", "blind"]},
    {"key": "YM", "primary": "YM", "basket": ["NQ", "ES", "SPX", "QQQ", "SPY", "DIA", "YM", "RTY"], "types": ["gamma", "blind"]},
]


def open_combobox(ws):
    r = evv(ws, "(function(){var b=document.querySelector('button[role=combobox][aria-haspopup=dialog]');if(!b)return 'no';b.click();return 'ok';})()", 720)
    time.sleep(1.0)
    return r


def get_chips(ws):
    c = evv(ws, """(function(){return [].slice.call(document.querySelectorAll('[data-slot=badge]')).map(function(b){return (b.textContent||'').trim().toUpperCase();});})()""", 725)
    return set(c) if c else set()


def click_option(ws, text):
    return evv(ws, """(function(){
      var o=[].slice.call(document.querySelectorAll('[role=option]')).find(function(x){return (x.textContent||'').trim().toUpperCase()===%s;});
      if(!o)return 'miss'; o.click(); return 'ok';
    })()""" % json.dumps(text), 726)


def is_dialog_open(ws):
    """Check if the combobox dialog is actually visible."""
    return evv(ws, """(function(){
      var d=document.querySelector('[role=dialog]');
      if(d) return true;
      var opts=document.querySelectorAll('[role=option]');
      return opts.length > 0;
    })()""", 727) == True


def select_basket(ws, basket):
    wanted = set(fmt(t).upper() for t in basket)
    # Try opening combobox up to 3 times if dialog doesn't appear
    for attempt in range(3):
        open_combobox(ws)
        time.sleep(1.2 if attempt > 0 else 0.8)
        if is_dialog_open(ws):
            break
        L("  WARN: dialog not open on attempt %d, retrying..." % (attempt + 1))
        escape(ws)
        time.sleep(0.5)
    for _ in range(4):
        chips = get_chips(ws)
        # remove extras (click a chipped option toggles it off)
        for c in chips - wanted:
            click_option(ws, c)
            time.sleep(0.3)
        chips = get_chips(ws)
        # add missing
        for w in wanted - chips:
            click_option(ws, w)
            time.sleep(0.3)
        chips = get_chips(ws)
        if chips == wanted:
            break
    L("  selected chips: " + str(chips))
    if not chips:
        L("  !! WARNING: No chips selected — section data will be empty!")
    ws.send(json.dumps({"id": 724, "method": "Input.dispatchKeyEvent",
                        "params": {"type": "keyDown", "key": "Escape", "windowsVirtualKeyCode": 27}}))
    time.sleep(0.8)


def set_type(ws, desired):
    for attempt in range(4):
        cur = evv(ws, "(function(){var t=[].slice.call(document.querySelectorAll('[data-slot=select-trigger]')).find(function(x){return (x.textContent||'').trim()!=='Select Tickers';});return t?t.textContent.trim():'?';})()", 730)
        if cur == desired:
            return cur
        evv(ws, "(function(){var t=[].slice.call(document.querySelectorAll('[data-slot=select-trigger]')).find(function(x){return (x.textContent||'').trim()!=='Select Tickers';});if(t)t.click();})()", 731)
        time.sleep(0.6)
        evv(ws, """(function(){var o=[].slice.call(document.querySelectorAll('[role=option],[data-slot=select-item]')).find(function(x){return (x.textContent||'').toUpperCase().indexOf(%s)>=0;});if(o)o.click();})()""" % json.dumps(desired.upper()), 732)
        time.sleep(0.8)
    return evv(ws, "(function(){var t=[].slice.call(document.querySelectorAll('[data-slot=select-trigger]')).find(function(x){return (x.textContent||'').trim()!=='Select Tickers';});return t?t.textContent.trim():'?';})()", 733)


def pre_text(ws):
    return evv(ws, "(function(){var x=document.querySelector('pre');return x?x.textContent:'NONE';})()", 740)


def reload_levels(ws):
    ws.send(json.dumps({"id": 700, "method": "Page.navigate", "params": {"url": "https://dashboard.menthorq.io/en/levels"}}))
    time.sleep(4.5)
    click_text(ws, "Accept All")
    time.sleep(1.0)


def capture_section(ws, sec):
    reload_levels(ws)
    out = {"gamma": "", "blind": ""}
    basket = sec["basket"]
    # MQ combobox caps selection at 5 tickers -> split into chunks of 5
    chunks = [basket[i:i + 5] for i in range(0, len(basket), 5)]
    for ci, chunk in enumerate(chunks):
        select_basket(ws, chunk)
        for typ in sec["types"]:
            set_type(ws, "Gamma Levels EOD" if typ == "gamma" else "Blindspots")
            click_text(ws, "Search")
            time.sleep(6)
            pre = pre_text(ws)
            if pre and pre != "NONE":
                out[typ] = (out[typ] + "\n" + pre).strip()
            syms = sorted(set(re_find(r"\$([A-Z0-9U]+):", pre or "")))
            L("  [%s chunk%d/%d %s] %s len=%d syms=%s" % (sec["key"], ci, len(chunks), ",".join(chunk), typ, len(pre or ""), syms))
    # dedupe identical lines (headers etc.) per type
    for typ in out:
        seen = set()
        uniq = []
        for ln in out[typ].splitlines():
            if ln.strip() and ln not in seen:
                seen.add(ln)
                uniq.append(ln)
        out[typ] = "\n".join(uniq)
    return out


import re


def re_find(pat, text):
    return re.findall(pat, text)


try:
    ts = get("http://localhost:9230/json")
    pages = [t for t in ts if t.get("type") == "page" and "/en/levels" in (t.get("url", "") or "")
             and not any(k in (t.get("url", "") or "") for k in ["login", "cognito", "wp-login"])]
    target = None
    ws = None
    for pg in pages:
        try:
            w = websocket.create_connection(pg["webSocketDebuggerUrl"], timeout=20)
            has = evv(w, "(function(){return !!document.querySelector(\"button[role=combobox][aria-haspopup=dialog]\");})()", 1)
            w.close()
            if has:
                target = pg
                break
        except Exception as ex:
            L("skip %s: %s" % (pg.get("id"), str(ex)[:60]))
    if not target and pages:
        target = pages[0]
    if not target:
        raise RuntimeError("no /en/levels page")
    L("using page: " + target["id"])
    ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=40)

    gamma_parts = []
    blind_parts = []
    for sec in SECTIONS:
        L("=== SECTION " + sec["key"] + " (primary " + sec["primary"] + ", basket " + ",".join(sec["basket"]) + ") ===")
        res = capture_section(ws, sec)
        gamma_parts.append(res.get("gamma", ""))
        blind_parts.append(res.get("blind", ""))
        open(TMP + (r"\gamma_%s.txt" % sec["key"]), "w", encoding="utf-8").write(res.get("gamma", ""))
        open(TMP + (r"\blind_%s.txt" % sec["key"]), "w", encoding="utf-8").write(res.get("blind", ""))
    ws.close()

    comb_g = "\n".join(gamma_parts)
    comb_b = "\n".join(blind_parts)
    open(TMP + r"\gamma_block.txt", "w", encoding="utf-8").write(comb_g)
    open(TMP + r"\blind_block.txt", "w", encoding="utf-8").write(comb_b)
    L("DONE gamma len=%d blind len=%d" % (len(comb_g), len(comb_b)))
except Exception:
    L("FATAL " + traceback.format_exc()[-1500:])

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(log))
