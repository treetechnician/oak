#!/usr/bin/env python3
"""Tests for summarize.py with known answers. Needs no model: a stand-in for Ollama runs on 127.0.0.1 for the
duration of the test and returns canned drafts, so the facts and the checks can be tested on their own.
Run:  python3 test/run_tests.py      (stop the real ollama service first if it uses port 11434: the test picks a free port)
"""
import http.server, importlib.util, json, os, sys, threading

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("summarize", os.path.join(HERE, "..", "summarize.py"))
sm = importlib.util.module_from_spec(spec); spec.loader.exec_module(sm)
SAMPLE = os.path.join(HERE, "sample-export.csv")
passed = failed = 0


def check(name, ok, detail=""):
    global passed, failed
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   {detail}"))
    passed, failed = passed + ok, failed + (not ok)


info, events = sm.read_export(SAMPLE)
events.sort(key=lambda e: (e.when, e.line))
check("reads header", info.get("Host") == "pop-os" and info.get("Viewer") == "Audit Trail Viewer 0.9.2")
check("reads 8 events", len(events) == 8, len(events))
check("event IDs are file line numbers", events[0].eid == "L9" and events[-1].eid == "L16", [e.eid for e in events])
check("'ran 3 times until' counts as 3", [e.count for e in events if e.eid == "L13"] == [3])
day4 = [e for e in events if e.when.day == 4]
day5 = [e for e in events if e.when.day == 5]
f4 = {f["title"]: f for f in sm.build_facts(day4)}
f5 = {f["title"]: f for f in sm.build_facts(day5)}
check("off-hours found and flagged", "4 events between 22:00 and 06:00" in f4["Off-hours activity"]["text"] and f4["Off-hours activity"]["flag"])
check("sudo counted, password once", "sudo started 1 time by" in f4["Admin use (sudo)"]["text"] and "password entered 1 time " in f4["Admin use (sudo)"]["text"])
check("failed sign-in counted and flagged", "Failed: 1." in f4["Sign-ins and sessions"]["text"] and f4["Sign-ins and sessions"]["flag"])
check("failed sign-in cited", "L12" in f4["Sign-ins and sessions"]["cites"])
check("program launches use the merged count", "3 launches of 1 different program;" in f5["Programs launched"]["text"])
check("password change flagged as account change", f5["Account changes"]["flag"] and "password changed (1)" in f5["Account changes"]["text"])
check("port-0 printer row flagged", f5["Viewer category '3d-printer'"]["flag"] and "1 name port 0" in f5["Viewer category '3d-printer'"]["text"])
check("no off-hours on day 5", f5["Off-hours activity"]["text"].startswith("No events"))

facts = sm.build_facts(day4)
ids = {e.eid for e in events}
good = "- tester used sudo 1 time at 23:10:00 [L10]\n- 1 sign-in failed [L12]"
p, c = sm.verify(good, facts, ids, "day 2026-12-04, all users")
check("good draft passes", not p, p)
p, _ = sm.verify("- something happened [L999]", facts, ids, "")
check("ID not in input is caught", any("does not exist" in x for x in p), p)
p, _ = sm.verify("- something happened [L14]", facts, ids, "")
check("ID in input but not in facts is caught", any("not among the facts" in x for x in p), p)
p, _ = sm.verify("- tester used sudo 5 times [L10]", facts, ids, "")
check("invented number is caught", any("number 5" in x for x in p), p)
p, _ = sm.verify("- 4 events happened off-hours [L10]", facts, ids, "")
check("number from a different fact than the one cited is caught", any("this statement cites" in x for x in p), p)
p, _ = sm.verify("\n".join(["- 1 sign-in failed [L12]"] * 11), facts, ids, "")
check("more than 10 statements is caught", any("limit is 10" in x for x in p), p)
p, _ = sm.verify("- tester used sudo 1 time [L10]", facts, ids, "")
check("uncited [REVIEW] fact is caught", any("[REVIEW] but no statement cites it" in x for x in p), p)
check("[REVIEW] facts come right after Scope", [f["flag"] for f in facts][:4] == [False, True, True, True], [f["flag"] for f in facts])
check("viewer terms in plain words", "session opened via sudo" in sm.facts_block(facts) and "started-session" not in sm.facts_block(facts))
check("long statement gives a style note", len(sm.notes_for("- " + "word " * 30 + "[L10]")) == 1)
many = [{"id": f"F{i}", "title": f"T{i}", "text": "x", "cites": [f"L{i}"], "flag": i in (5, 12)} for i in range(1, 14)]
given = sm.for_model(many)
check("model gets at most 9 facts", len(given) == 9, len(given))
check("Scope and every [REVIEW] fact always given", given[0]["id"] == "F1" and all(f in given for f in many if f["flag"]))
check("facts given keep their order", [f["id"] for f in given] == sorted((f["id"] for f in given), key=lambda x: int(x[1:])))
f5l = sm.build_facts(day5); ids5 = {e.eid for e in events}
pr = [f for f in f5l if f.get("caveat")]
check("port-0 fact carries a caveat to keep", pr and pr[0]["caveat"] == "treat with care" and "Caveat to keep" in sm.facts_block(pr))
c = pr[0]["cites"][0]
p, _ = sm.verify(f"- 1 event was classified as 3d-printer [{c}]", f5l, ids5, "")
check("missing caveat is caught", any("caveat" in x for x in p), p)
p, _ = sm.verify(f"- 1 event was classified as 3d-printer; treat with care [{c}]", f5l, ids5, "")
check("kept caveat passes", not any("caveat" in x for x in p), p)
p, _ = sm.verify("- tester used sudo", facts, ids, "")
check("statement without citation is caught", any("no citation" in x for x in p), p)

# end to end with a stand-in model on a free local port
class Fake(http.server.BaseHTTPRequestHandler):
    reply = good
    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Fake.seen = req
        body = json.dumps({"model": req["model"], "response": Fake.reply, "prompt_eval_count": 500, "eval_count": 40}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

srv = http.server.HTTPServer(("127.0.0.1", 0), Fake)
threading.Thread(target=srv.serve_forever, daemon=True).start()
sm.OLLAMA_URL = f"http://127.0.0.1:{srv.server_port}/api/generate"
version, body = sm.load_prompt()
prompt = body.replace("{SCOPE}", "day 2026-12-04, all users").replace("{FACTS}", sm.facts_block(facts))
draft, data = sm.ask_model(prompt)
r = Fake.seen
check("request: temperature 0, thinking off, no streaming, context 4096",
      r["options"]["temperature"] == 0 and r["think"] is False and r["stream"] is False and r["options"]["num_ctx"] == 4096, r)
check("prompt contains the facts and no raw rows", "F1 Scope" in r["prompt"] and "/home/tester/a.txt" not in r["prompt"])
check("prompt version read", version == "1.3", version)
sm.OLLAMA_URL = "http://192.168.0.5:11434/api/generate"
try:
    sm.ask_model("x"); check("refuses a non-local model address", False)
except SystemExit:
    check("refuses a non-local model address", True)
srv.shutdown()
print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
