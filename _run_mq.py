import sys, json, traceback
sys.path.insert(0, r"D:\MyPythonProjects_2\FIREBASE_IMAGE_LEVELS_ANALYZER - Copy (7) - v2\packages\analysis-service\services")
import menthorq_source as mq
import grouping_service

open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\mq_started.txt", "w").write("start")
try:
    sym = "ESU2026"
    tok = mq.capture_bearer_token(mq.DEBUG_PORT)
    open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\mq_token.txt", "w").write("tok_len=%d" % len(tok))
    g = mq.fetch_gamma_levels(sym, tok)
    s = mq.fetch_swing_levels(sym, tok)
    lv = mq.to_project_levels(sym, g, s)
    grouped = grouping_service.group_levels(lv)
    out = {"symbol": sym, "raw_gamma": g, "raw_swing": s, "grouped_levels": grouped}
    with open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\mq_run.txt", "w", encoding="utf-8") as f:
        f.write(json.dumps(out, indent=2, default=str))
    print("raw levels", len(lv), "grouped", len(grouped))
    for L in grouped:
        print(L["group"], "|", L["name"], "|", L["value"])
except Exception:
    open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\mq_err.txt", "w", encoding="utf-8").write(traceback.format_exc())
    print("ERROR", traceback.format_exc()[-500:])
