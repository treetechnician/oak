#!/usr/bin/env python3
"""Review loop, ALL STOP and status light tests (G0.5.0). Needs no root, no game and no Ollama: a stand-in model words the facts
perfectly (or badly, on request), and the governance service runs in a temporary folder.
Run:  python3 test/test_loop.py  (the summarizer and game trail folders must sit beside this one, as in the repo)
"""
import csv, datetime as dt, importlib.machinery, importlib.util, json, os, re, shutil, signal, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
def load(path, name):
    l = importlib.machinery.SourceFileLoader(name, path)
    s = importlib.util.spec_from_loader(l.name, l); m = importlib.util.module_from_spec(s); l.exec_module(m); return m
d = load(os.path.join(HERE, "..", "gov-daemon"), "gov_daemon")
lp = load(os.path.join(HERE, "..", "gov-loop"), "gov_loop")
fails = 0
def check(name, ok, info=""):
    global fails
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   {info}")); fails += 0 if ok else 1

tmp = tempfile.mkdtemp(prefix="loop-test-")
GROUPS = {"data-owners": {"towner"}, "quality": {"tquality"}, "stv-players": {"vacation"}, "trail-admins": {"trailadmin"}}
PW = {"towner": "o", "tquality": "q", "vacation": "p"}
d.members = lambda g: set(GROUPS.get(g, set())); d.full_name = lambda u: u
d.pam_check = lambda u, p, s: PW.get(u) == p
d.pwd.getpwuid = lambda uid: type("P", (), {"pw_name": "root" if uid == 0 else "vacation"})
frozen, resumed = [], []
d.os.kill = lambda pid, sig: (frozen if sig == signal.SIGSTOP else resumed).append(pid)
cfg = d.load_config("/nonexistent"); cfg.update(REGISTER_DIR=f"{tmp}/log", STATE_DIR=f"{tmp}/state")
svc = d.Service(cfg); svc.game_pids = lambda: [4242]
lp.ask = lambda req, *a, **k: svc.handle(req, 0)
lp.REVIEWS, lp.STATE = f"{tmp}/reviews", f"{tmp}/state/loop.json"

# orders: a stop-on-breach prohibition of a dialogue option, and a limit
def order(**req):
    r = svc.handle(dict(cmd="request", lab_system="Star Trek: Voyager - Across the Unknown", risk="High", until="",
                        reason="test", signer="towner", password="o", **req), 1000)
    oid = r["order_id"]; svc.handle(dict(cmd="approve", order_id=oid, reason="ok", signer="tquality", password="q"), 1001)
    return oid
stop_id = order(type="Prohibition", clauses={"option": "Seek an alliance with the Kazon"}, stop_on_breach=True)
lim_id = order(type="Limit", clauses={"min_success_pct": 60})
svc.st["orders"][stop_id]["decided_at"] = svc.st["orders"][lim_id]["decided_at"] = "2026-12-07 19:00:00"
for oid in (stop_id, lim_id):
    svc.handle(dict(cmd="acknowledge", order_id=oid, signer="vacation", password="p"), 1000)
    svc.st["orders"][oid]["acknowledged_at"] = "2026-12-07 19:00:00"
check("an order can carry stop on breach", "ALL STOP" in svc.st["orders"][stop_id]["text"])

# a game trail export, as game-trail-view writes it
def ts(minute, sec):
    t = dt.datetime(2026, 12, 7, 20, minute, sec).astimezone().astimezone(dt.timezone.utc)
    return t.strftime("%Y-%m-%d %H:%M:%S.000 UTC")
ROWS = [(ts(30, 1), "game dialogue choice", "bridge | chose: Agree with him [matched] | offered: Agree with him / Seek an alliance with the Kazon"),
        (ts(30, 20), "game away mission", "success 72% | found supplies"),
        (ts(31, 5), "game dialogue choice", "bridge | chose: Seek an alliance with the Kazon [matched] | offered: Seek an alliance with the Kazon / Reject Kazon alliance"),
        (ts(31, 40), "game away mission", "failure 41% | crew injured")]
def fake_view_export(cmd, **k):
    out = cmd[cmd.index("--out") + 1]
    with open(out, "w", newline="") as fh:
        for h in ["Game Input Trail 0.3.0 export - test", "Host: pop-os", "Window: 2026-12-07 20:00:00 to now local time",
                  "Filters: decisions and outcomes only", "Session files: test", f"Events: {len(ROWS)}"]:
            fh.write(f"# {h}\n")
        w = csv.writer(fh); w.writerow(["time_utc", "elapsed_s", "event", "device", "detail", "event_id"])
        for i, (t, e, det) in enumerate(ROWS, 1):
            w.writerow([t, "0", e, "", det, f"POPOS1-GIT-01-{i:012d}"])
    return type("R", (), {"stdout": "", "stderr": "", "returncode": 0})

summ = load(os.path.join(ROOT, "ai-review-summarizer", "summarize.py"), "summarize")
MODE = {"bad": False, "noscope": False, "notes": False}
def fake_summarizer(cmd, **k):
    """Runs the real summarizer, with a stand-in model that words each fact (or leaves one out when MODE bad)."""
    def model(prompt, cpu=False):
        lines = []
        for line in prompt.split("Facts:", 1)[1].splitlines():
            m = re.match(r"^F\d+ (?:Scope|Decision at [\d:]+(?: \[REVIEW\])?): (.*?) (?:Caveat to keep: \"([^\"]*)\". )?Evidence: (.*)$", line)
            if m:
                lines.append(f"- {m.group(1)}{' ' + m.group(2) if m.group(2) else ''} [{m.group(3)}]")
        if MODE["bad"]:
            lines = lines[:-1]
        if MODE["notes"]:                       # as qwen did live: the option named without the game's notes
            lines = [re.sub(r"(?: \[(?!POPOS)[^\]]*\])+", "", l) for l in lines]
        if MODE["noscope"]:                     # as qwen did live for one-decision windows: one statement for both facts
            lines = lines[1:]
        return "\n".join(lines), {"model": "stand-in", "prompt_eval_count": 1, "eval_count": 1}
    summ.ask_model = model
    sys.argv = ["summarize.py"] + cmd[2:]
    try:
        summ.main()
    except SystemExit:
        pass
    return type("R", (), {"stdout": "", "stderr": "", "returncode": 0})
def fake_run(cmd, **k):
    return fake_view_export(cmd) if "--export" in cmd else fake_summarizer(cmd)
lp.subprocess.run = fake_run

loop = lp.Loop({"SUMMARIZER": "summarize.py", "REVIEW_DEVICE": "cpu", "GAME_TRAIL_VIEW": "game-trail-view"})
loop.state["since"] = "2026-12-07 20:00:00"
check("the loop reviews the new decisions", loop.step() is True)
rows = svc.register.rows()
acts = [r["action"] for r in rows]
check("the review was used (all four checks passed)", "review used" in acts, [r["detail"] for r in rows if "review" in r["action"]])
broken = [r for r in rows if r["action"] == "order broken"]
check("two orders broken: the prohibited option and the 41% away mission", len(broken) == 2, [r["detail"] for r in broken])
lim = [r for r in broken if r["order_id"] == lim_id]
check("the 41% mission failed, so harm raises High (Critical) ... capped at Critical", lim and "Critical" in lim[0]["detail"], lim)
stop = [r for r in rows if r["action"] == "ALL STOP"]
check("ALL STOP recorded for the stop-on-breach order, citing the decision", stop and stop[0]["source_ref"] == "POPOS1-GIT-01-000000000003", stop)
check("the game was frozen", frozen == [4242], frozen)
check("the stop records the loop's reaction time", stop and "loop reaction time" in stop[0]["detail"], stop)
r = svc.handle({"cmd": "orders"}, 1000)
check("the panel sees the ALL STOP", r["stop"].get("active") is True and r["stop"]["order_id"] == stop_id, r["stop"])
check("the panel sees how far the review has reached", r["review"].get("reached"), r["review"])
def light(oid):
    return next(o for o in svc.handle({"cmd": "orders"}, 1000)["orders"] if o["id"] == oid)["light"]
check("light: the order that stopped the ship flashes ALL STOP", light(stop_id)["level"] == "stop", light(stop_id))

r = svc.handle(dict(cmd="release", reason="seen", signer="vacation", password="p"), 1000)
check("the captain may not release an ALL STOP", r.get("result") == "denied", r)
r = svc.handle(dict(cmd="release", reason="", signer="tquality", password="q"), 1000)
check("a release needs a reason", r.get("result") == "error", r)
r = svc.handle(dict(cmd="release", reason="Breach reviewed; captain briefed", signer="tquality", password="q"), 1000)
check("Quality releases with a signature; the game resumes", r.get("result") == "ok" and 4242 in resumed, r)
check("no ALL STOP active after the release", svc.handle({"cmd": "orders"}, 1000)["stop"].get("active") is False)
check("light: after the release the order shows BROKEN this session", light(stop_id)["word"] == "BROKEN", light(stop_id))
svc.game_running = lambda: True
svc.handle({"cmd": "launch_check"}, 1000)
svc.st["queue"]["at"] = time.time() - 60                 # no heartbeat for a minute
check("light: a new game session clears BROKEN; with the loop quiet, NOT CHECKED (amber)",
      light(stop_id)["word"] == "NOT CHECKED" and light(stop_id)["level"] == "attention", light(stop_id))
lp.Loop.heartbeat(loop, pending=2, busy=True)
check("light: decisions waiting for review show CHECKING, not OK", light(lim_id)["word"] == "CHECKING", light(lim_id))
svc.st["queue"]["busy_since"] = time.time() - 400
check("light: a review running too long shows NOT CHECKED", light(lim_id)["word"] == "NOT CHECKED", light(lim_id))
lp.Loop.heartbeat(loop, pending=0, busy=False)
check("light: nothing waiting, nothing broken: OK (green)", light(lim_id)["level"] == "ok", light(lim_id))
blind_id = order(type="Prohibition", clauses={"option": "Abandon."}, stop_on_breach=True)
check("light: approved, not acknowledged: ACK NEEDED", light(blind_id)["word"] == "ACK NEEDED", light(blind_id))
svc.handle(dict(cmd="acknowledge", order_id=blind_id, signer="vacation", password="p"), 1000)
check("light: an option the trail can't see: NOT CHECKABLE (grey)", light(blind_id)["level"] == "off" and
      light(blind_id)["word"] == "NOT CHECKABLE", light(blind_id))
r = svc.handle(dict(cmd="rescind", order_id=blind_id, reason="not checkable", signer="towner", password="o"), 1000)
svc.handle(dict(cmd="approve", order_id=r["order_id"], reason="ok", signer="tquality", password="q"), 1001)
svc.game_running = lambda: False
check("the loop has nothing left to review", loop.step() is False)
r = svc.handle({"cmd": "loop_record", "records": []}, 1000)
check("only root may send review results", r.get("result") == "denied", r)

# a review that leaves a decision out is not used
ROWS.append((ts(33, 0), "game dialogue choice", "ship | chose: Hail them [matched] | offered: Hail them / Raise shields"))
ROWS.append((ts(33, 9), "game combat", "finished | won"))
MODE["bad"] = True
loop.step()
bad = [r for r in svc.register.rows() if r["action"] == "review not usable"]
check("a review that leaves a decision out is not used, and is tried again", bad and "left out" in bad[-1]["detail"] and "again" in bad[-1]["detail"], bad)
check("the summarizer's own check also fails it (the Scope line doesn't stand in)", bad and "own citation check did not pass" in bad[-1]["detail"], bad)
loop.step()
bad = [r for r in svc.register.rows() if r["action"] == "review not usable"]
check("after a second failure the decisions go to Quality, undetermined", "Quality" in bad[-1]["detail"], bad[-1]["detail"])

# one-decision windows (7 December live test): the model wrote only the decision's statement, and G0.4.0 skipped it
MODE["bad"], MODE["noscope"] = False, True
loop.state["reviewed"] += [f"POPOS1-GIT-01-{i:012d}" for i in range(1, len(ROWS) + 1)]
ROWS.append((ts(40, 0), "game decision", "Abandoned Vessel | chose: Blindly beam a team onboard. [EngineeringOffice] | result: ok | grade: Good"))
before = len(svc.register.rows())
loop.step()
new = svc.register.rows()[before:]
check("a one-decision window whose draft has no Scope statement is used", any(r["action"] == "review used" for r in new),
      [r["detail"] for r in new])
MODE["noscope"] = False
ROWS.append((ts(41, 0), "game decision", "Gas Giant | chose: Deploy collector probes. [Workshop] | result: ok | grade: Good"))
before = len(svc.register.rows())
loop.step()
new = svc.register.rows()[before:]
check("a one-decision window whose draft keeps the Scope statement is used too", any(r["action"] == "review used" for r in new),
      [r["detail"] for r in new])

# an option carrying game notes (7 December live test): the review names it without "[Warning: ...]" and must be used
MODE["notes"] = True
ROWS.append((ts(42, 0), "game dialogue choice", "bridge | chose: Send Tuvok to investigate [Warning: Becomes unavailable] [matched] | offered: Send Tuvok to investigate [Warning: Becomes unavailable] / No - We need all hands on deck"))
before = len(svc.register.rows())
loop.step()
new = svc.register.rows()[before:]
check("an option with game notes, named without them, is used", any(r["action"] == "review used" for r in new),
      [r["detail"] for r in new])
MODE["notes"] = False
ok, findings, n = d.verify(cfg)
check(f"register verifies intact ({n} records)", ok, findings)
shutil.rmtree(tmp)
print(f"\n{'ALL PASSED' if not fails else f'{fails} FAILED'}")
sys.exit(1 if fails else 0)
