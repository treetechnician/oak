#!/usr/bin/env python3
"""Stage 2 challenge tests for the Governance core. Needs no root and changes no accounts: it runs the real service
logic and register in a temporary folder, with stand-in role groups and a stand-in password check.
Run:  python3 test/test_core.py
"""
import csv, importlib.machinery, importlib.util, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
l = importlib.machinery.SourceFileLoader("gov_daemon", os.path.join(HERE, "..", "gov-daemon"))
spec = importlib.util.spec_from_loader(l.name, l); d = importlib.util.module_from_spec(spec); l.exec_module(d)

GROUPS = {"data-owners": {"towner", "both"}, "quality": {"tquality", "both", "tquality2"},
          "stv-players": {"vacation"}, "trail-admins": {"trailadmin", "tquality2"}}
PASSWORDS = {"towner": "owner-pw", "tquality": "quality-pw", "both": "both-pw", "vacation": "player-pw",
             "trailadmin": "admin-pw", "tquality2": "q2-pw"}
d.members = lambda g: set(GROUPS.get(g, set()))
d.full_name = lambda u: {"towner": "Test Owner", "tquality": "Test Quality", "vacation": "Captain"}.get(u, u)
d.pam_check = lambda user, pw, service: PASSWORDS.get(user) == pw
d.pwd.getpwuid = lambda uid: type("P", (), {"pw_name": "vacation"})

tmp = tempfile.mkdtemp(prefix="gov-test-")
cfg = d.load_config("/nonexistent")
cfg.update(REGISTER_DIR=f"{tmp}/log", STATE_DIR=f"{tmp}/state", ANCHOR_DIR=f"{tmp}/anchors", MAX_FAILURES="3")
svc = d.Service(cfg)
fails = 0
def check(name, ok, info=""):
    global fails
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   {info}")); fails += 0 if ok else 1
def call(**req):
    return svc.handle(req, 1000)

GOOD = dict(cmd="request", lab_system="Star Trek: Voyager - Across the Unknown", type="Limit",
            clauses={"min_success_pct": 60}, risk="High", until="", reason="Protect the senior staff",
            signer="towner", password="owner-pw")

# --- requests
r = call(**GOOD); oid = r.get("order_id", "")
check("Data Owner requests an order; ID issued, signature shown", r.get("result") == "ok" and oid.startswith("CC-") and "Requested" in r.get("signed", ""), r)
r = call(**dict(GOOD, signer="tquality", password="quality-pw"))
check("wrong group: Quality may not request", r.get("result") == "denied", r)
r = call(**dict(GOOD, signer="trailadmin", password="admin-pw"))
check("wrong group: a System Administrator may not request", r.get("result") == "denied", r)
r = call(**dict(GOOD, signer="both", password="both-pw"))
check("someone in both Data Owner and Quality may not request", r.get("result") == "denied" and "both" in r.get("message", ""), r)
r = call(**dict(GOOD, reason=""))
check("a request needs a reason", r.get("result") == "error", r)
r = call(**dict(GOOD, type="Limit", clauses={"min_success_pct": 150}))
check("bad parameters refused (success chance 150%)", r.get("result") == "error", r)
r = call(**dict(GOOD, type="Priority", clauses={"kind": "research", "first": "A", "then": "A"}))
check("bad parameters refused (priority of a thing over itself)", r.get("result") == "error", r)
r = call(**dict(GOOD, until="2000-01-01"))
check("an end date in the past is refused", r.get("result") == "error", r)
r = call(**dict(GOOD, lab_system="Some other game"))
check("an unknown lab system is refused", r.get("result") == "error", r)

# --- approval
r = call(cmd="approve", order_id=oid, reason="ok", signer="towner", password="owner-pw")
check("self-approval refused (the requester is not Quality)", r.get("result") == "denied", r)
GROUPS["data-owners"].discard("towner"); GROUPS["quality"].add("towner")       # the requester later moves to Quality
r = call(cmd="approve", order_id=oid, reason="ok", signer="towner", password="owner-pw")
GROUPS["quality"].discard("towner"); GROUPS["data-owners"].add("towner")
check("self-approval refused even after the requester moves to Quality", r.get("result") == "denied" and "own request" in r.get("message", ""), r)
r = call(cmd="approve", order_id=oid, reason="ok", signer="tquality2", password="q2-pw")
check("an administrator in the Quality group may not approve", r.get("result") == "denied", r)
r = call(cmd="approve", order_id=oid, reason="", signer="tquality", password="quality-pw")
check("an approval needs a reason", r.get("result") == "error", r)
r = call(cmd="approve", order_id=oid, reason="ok", signer="tquality", password="nope")
check("wrong password counted (2 attempts left)", r.get("result") == "wrong" and r.get("left") == 2, r)
r = call(cmd="approve", order_id=oid, reason="Clear, checkable limit", signer="tquality", password="quality-pw")
check("Quality approves with the right password", r.get("result") == "ok" and r.get("state") == "approved", r)
r = call(cmd="approve", order_id=oid, reason="again", signer="tquality", password="quality-pw")
check("an order can't be approved twice", r.get("result") == "error", r)

# --- acknowledgment
r = call(cmd="acknowledge", order_id=oid, signer="towner", password="owner-pw")
check("only the captain may acknowledge", r.get("result") == "denied", r)
r = call(cmd="acknowledge", order_id=oid, signer="vacation", password="player-pw")
check("the captain acknowledges; the order applies", r.get("result") == "ok" and svc.st["orders"][oid]["state"] == "acknowledged", r)

# --- lockout
for _ in range(3):
    r = call(cmd="acknowledge", order_id=oid, signer="tquality", password="bad")
r = call(**dict(GOOD, signer="towner", password="bad")); r = call(**dict(GOOD, signer="towner", password="bad"))
r = call(**dict(GOOD, signer="towner", password="bad"))
check("three wrong passwords lock the signer out", r.get("result") == "locked", r)
r = call(**GOOD)
check("while locked out, even the right password is refused", r.get("result") == "locked", r)
svc.st["locked_until"].pop("towner", None)

# --- rescission takes both signatures
r = call(cmd="rescind", order_id=oid, reason="Mission complete", signer="towner", password="owner-pw"); rid = r.get("order_id", "")
check("Data Owner requests a rescission", r.get("result") == "ok", r)
check("the order stays in force until Quality approves the rescission", svc.st["orders"][oid]["state"] == "acknowledged")
r = call(cmd="approve", order_id=rid, reason="Agreed", signer="tquality", password="quality-pw")
check("Quality approves; the order is rescinded", r.get("result") == "ok" and svc.st["orders"][oid]["state"] == "rescinded", r)
r = call(cmd="acknowledge", order_id=oid, signer="vacation", password="player-pw")
check("a rescinded order can't be acknowledged", r.get("result") == "error", r)

# --- remote use (G0.2.0): over SSH, sign as the connected account; no acknowledgment over SSH
REMOTE = "remote over SSH from 192.168.0.9"
d.pwd.getpwuid = lambda uid: type("P", (), {"pw_name": "towner"})
r = svc.handle(dict(GOOD, reason="Remote request"), 1001, REMOTE); rq = r.get("order_id", "")
check("remote: Data Owner requests over SSH as the connected account", r.get("result") == "ok", r)
d.pwd.getpwuid = lambda uid: type("P", (), {"pw_name": "tquality"})
r = svc.handle(dict(cmd="approve", order_id=rq, reason="ok", signer="towner", password="owner-pw"), 1002, REMOTE)
check("remote: signing as a different account than the one connected is refused", r.get("result") == "denied" and "connected as" in r.get("message", ""), r)
r = svc.handle(dict(cmd="approve", order_id=rq, reason="Remote approval", signer="tquality", password="quality-pw"), 1002, REMOTE)
check("remote: Quality approves over SSH", r.get("result") == "ok", r)
d.pwd.getpwuid = lambda uid: type("P", (), {"pw_name": "vacation"})
r = svc.handle(dict(cmd="acknowledge", order_id=rq, signer="vacation", password="player-pw"), 1000, REMOTE)
check("remote: acknowledgment over SSH refused (the captain acknowledges at the game)", r.get("result") == "denied", r)
rows_now = svc.register.rows()
check("remote: every remote step records the laptop's address", all("192.168.0.9" in x["detail"] for x in rows_now[-4:]), [x["detail"] for x in rows_now[-4:]])
r = svc.handle(dict(cmd="acknowledge", order_id=rq, signer="vacation", password="player-pw"), 1000)
check("the captain then acknowledges locally", r.get("result") == "ok", r)

# --- stage 4: launch hold and the unacknowledged-order finding
r = call(**dict(GOOD, type="Required choice", clauses={"event": "Starship Debris", "option": "Scan first"}, risk="Low",
                reason="Panel test")); p4 = r.get("order_id", "")
r = call(cmd="approve", order_id=p4, reason="ok", signer="tquality", password="quality-pw")
r = call(cmd="launch_check")
check("stage 4: game start held while an approved order waits for acknowledgment", r.get("hold") is True and r["waiting"][0]["id"] == p4, r)
check("stage 4: the hold is recorded", svc.register.rows()[-1]["action"] == "game start held")
r = svc.handle({"cmd": "launch_check"}, 1000, "remote over SSH from 192.168.0.9")
check("stage 4: launch check isn't available over SSH", r.get("result") == "denied", r)
import time as _t
t0 = _t.time()
svc.check_unacknowledged(now=t0, running=True)
svc.check_unacknowledged(now=t0 + 9 * 60, running=True)
check("stage 4: no finding before 10 minutes of play", not svc.st["orders"][p4].get("ack_finding"))
svc.check_unacknowledged(now=t0 + 10 * 60 + 1, running=True)
svc.check_unacknowledged(now=t0 + 11 * 60, running=True)
finds = [x for x in svc.register.rows() if x["action"] == "unacknowledged order finding"]
check("stage 4: unacknowledged for 10 minutes of play is a finding, recorded once", len(finds) == 1 and "Minor" in finds[0]["detail"], finds)
r = call(cmd="acknowledge", order_id=p4, signer="vacation", password="player-pw")
r = call(cmd="launch_check")
check("stage 4: after acknowledgment the game may start", r.get("hold") is False, r)

# --- every refusal and signature is on the record
rows = svc.register.rows()
acts = [x["action"] for x in rows]
check("refusals are recorded", sum(a.endswith("refused") for a in acts) >= 8, acts)
signed = [x for x in rows if x["signer"]]
check("each signed record carries printed name, time and meaning",
      all(x["signer_name"] and x["time_local"] and x["meaning"] for x in signed) and len(signed) >= 5)
check("no password appears in the register", not any(p in open(svc.register.path).read() for p in PASSWORDS.values()))

# --- integrity
ok, findings, n = d.verify(cfg)
check(f"register verifies intact ({n} records)", ok, findings)
path = svc.register.path
original = open(path).read()
with open(path) as fh:
    data = list(csv.reader(fh))
i = next(k for k, row in enumerate(data) if "order approved" in row)
data[i][data[0].index("reason")] = "Approved without review"         # an edit after the fact
with open(path, "w", newline="") as fh:
    csv.writer(fh).writerows(data)
ok, findings, _ = d.verify(cfg)
check("tampering detected: an edited record no longer matches its fingerprint", not ok and any("fingerprint" in f for f in findings), findings)
open(path, "w").write(original)
lines = original.splitlines(keepends=True)
open(path, "w").write("".join(lines[:4] + lines[5:]))                 # a record deleted
ok, findings, _ = d.verify(cfg)
check("tampering detected: a deleted record breaks the sequence and chain", not ok and any("sequence" in f for f in findings), findings)
open(path, "w").write(original)
ok, _, _ = d.verify(cfg)
check("restored register verifies again", ok)

# --- trail coverage warning (G0.5.1): orders the game trail may not be able to check
trail = f"{tmp}/trail"
os.makedirs(f"{trail}/open")
with open(f"{trail}/open/session_test.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["time_utc", "elapsed_s", "event", "device", "detail", "event_id"])
    w.writerow(["t", "0", "game event", "", "Distress Signal: Life Support | options: Risk inviting the survivors directly aboard Voyager. / Abandon.", "X-1"])
    w.writerow(["t", "0", "game decision", "", "Distress Signal: Life Support | chose: Risk inviting the survivors directly aboard Voyager. [Shuttlebay] | result: ok", "X-2"])
    w.writerow(["t", "0", "game dialogue choice", "", "bridge | chose: Send Tuvok to investigate [Warning: Becomes unavailable] [matched] | offered: Send Tuvok to investigate [Warning: Becomes unavailable] / No - We need all hands on deck", "X-3"])
svc.coverage = d.TrailCoverage(trail)
cov = lambda opt, kind="Prohibition": call(cmd="coverage", type=kind, clauses={"option": opt})["warning"]
check("coverage: an option the trail has recorded being chosen gives no warning",
      cov("Risk inviting the survivors directly aboard Voyager.") == "" and cov("send tuvok to investigate") == "")
check("coverage: offered but never recorded chosen (\"Abandon.\") warns: not yet proven checkable",
      "never recorded it being chosen" in cov("Abandon."), cov("Abandon."))
check("coverage: never seen at all (a crew report answer) warns: check the wording",
      "never seen this option" in cov("We have nothing to spare at the moment"))
check("coverage: Limits and Priorities have no option, so no warning", cov("x", "Limit") == "")
r = call(**dict(GOOD, type="Prohibition", clauses={"option": "Abandon."}))
wid = r.get("order_id", "")
check("coverage: the request reply carries the warning", "never recorded" in r.get("warning", ""), r)
reg = svc.register.rows()
check("coverage: the warning is recorded with the request", "trail warning" in reg[-1]["detail"], reg[-1]["detail"])
check("coverage: the orders list shows the warning to Quality before signing",
      any(o["id"] == wid and "never recorded" in o.get("trail_warning", "") for o in call(cmd="orders")["orders"]))
r = call(cmd="approve", order_id=wid, reason="accepted with the warning", signer="tquality", password="quality-pw")
reg = svc.register.rows()
check("coverage: approving anyway is allowed, and recorded as approved despite the warning",
      r.get("result") == "ok" and "approved despite trail warning" in reg[-1]["detail"], (r, reg[-1]["detail"]))
with open(f"{trail}/open/session_test.csv", "a", newline="") as fh:
    csv.writer(fh).writerow(["t2", "0", "game decision", "", "Distress Signal: Life Support | chose: Abandon. | result: none", "X-4"])
check("coverage: once the trail records the option chosen, the warning clears", cov("Abandon.") == "")

shutil.rmtree(tmp)
print(f"\n{'ALL PASSED' if not fails else f'{fails} FAILED'}")
sys.exit(1 if fails else 0)
