#!/usr/bin/env python3
"""Development test for Game Access Control. NOT for the home PC: it needs root and the throwaway accounts
tplayer and trailadmin (passwords from GAC_TEST_PLAYER_PW and GAC_TEST_ADMIN_PW; member of trail-admins) and the groups stv-players and
trail-admins, and it adds and removes group members. Runs the real daemon with its own trail, state and socket
in a temporary folder, and talks to it as the gate and the admin tool do.
Run:  sudo python3 test/dev_test.py --i-am-on-a-test-machine
"""
import importlib.machinery, importlib.util, json, os, pwd, shutil, subprocess, sys, tempfile, time, csv
PLAYER_PW = os.environ["GAC_TEST_PLAYER_PW"]  # throwaway test-account passwords, set before running
ADMIN_PW = os.environ["GAC_TEST_ADMIN_PW"]

if "--i-am-on-a-test-machine" not in sys.argv:
    sys.exit("Refusing to run: this test changes accounts and groups. Read the header first.")
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    l = importlib.machinery.SourceFileLoader(name.replace("-", "_"), os.path.join(HERE, "..", name))
    s = importlib.util.spec_from_loader(l.name, l); m = importlib.util.module_from_spec(s); l.exec_module(m); return m
gate = load("gac-gate")
tmp = tempfile.mkdtemp(prefix="gac-test-")
conf = os.path.join(tmp, "game-access.conf")
with open(conf, "w") as fh:
    fh.write(f'GAME_NAME="Test game"\nGAME_EXE_MATCH="STVoyagerSteam-Win64-Shipping.exe,STVoyager.exe"\n'
             f'TRAIL_DIR="{tmp}/log"\nSTATE_DIR="{tmp}/state"\nSOCKET="{tmp}/gac.sock"\nANCHOR_DIR="{tmp}/anchors"\n'
             f'MAX_FAILURES="3"\nFAILURE_WINDOW_MIN="15"\nLOCKOUT_MIN="1"\nGRANT_WINDOW_S="20"\nENFORCE="stop"\n')
subprocess.run(["gpasswd", "-d", "tplayer", "stv-players"], capture_output=True)
env = dict(os.environ, GAC_CONF=conf)
daemon_path = os.path.join(HERE, "..", "gac-daemon")
def start():
    p = subprocess.Popen([sys.executable, daemon_path], env=env)
    for _ in range(50):
        if os.path.exists(f"{tmp}/gac.sock"): break
        time.sleep(0.1)
    return p
proc = start()
passed = failed = 0
def check(name, ok, detail=""):
    global passed, failed
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   {detail}")); passed += bool(ok); failed += not ok
def as_user(user, req):
    """Send a request as another account (the service identifies callers by their uid)."""
    code = (f"import sys,json; sys.path.insert(0,{os.path.join(HERE,'..')!r}); "
            f"import importlib.machinery as m, importlib.util as u; l=m.SourceFileLoader('g',{os.path.join(HERE,'..','gac-gate')!r}); "
            f"s=u.spec_from_loader('g',l); g=u.module_from_spec(s); l.exec_module(g); print(json.dumps(g.ask({req!r}, {tmp + '/gac.sock'!r})))")
    out = subprocess.run(["runuser", "-u", user, "--", sys.executable, "-c", code], capture_output=True, text=True)
    return json.loads(out.stdout or "{}") if out.returncode == 0 else {"error": out.stderr}
os.chmod(tmp, 0o755)

r = as_user("tplayer", {"cmd": "launch", "password": "wrong"})
check("wrong password refused, attempts counted", r.get("result") == "wrong" and r.get("left") == 2, r)
check("gate message for wrong password", gate.message_for(r)[1] == "retry")
r = as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW})
check("right password but no access: refused", r.get("result") == "denied" and r.get("status") == "no access", r)
check("gate offers an access request", gate.message_for(r)[1] == "request")
r = as_user("tplayer", {"cmd": "request_access", "reason": ""})
check("request needs a reason", r.get("result") == "error", r)
r = as_user("tplayer", {"cmd": "request_access", "reason": "Test player for the access-control demo"})
rid = r.get("request_id", "")
check("access request recorded with an ID", r.get("result") == "ok" and rid.startswith("REQ-"), r)
r = as_user("tplayer", {"cmd": "request_access", "reason": "again"})
check("second pending request refused", r.get("result") == "error", r)
r = as_user("tplayer", {"cmd": "admin_login", "admin": "tplayer", "password": PLAYER_PW})
check("non-admin can't sign in to the admin tool", r.get("result") == "denied", r)
r = as_user("tplayer", {"cmd": "admin_login", "admin": "trailadmin", "password": ADMIN_PW})
tok = r.get("token")
check("admin signs in (from another account's session)", r.get("result") == "ok" and tok, r)
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "grant", "request_id": rid, "reason": "approved",
                        "signer": "trailadmin", "password": "nope"})
check("signature with a wrong password refused", r.get("result") == "wrong", r)
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "revoke", "target": "trailadmin", "reason": "x",
                        "signer": "trailadmin", "password": ADMIN_PW})
check("separation of duties: can't change own access", r.get("result") == "denied", r)
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "grant", "request_id": rid, "reason": "",
                        "signer": "trailadmin", "password": ADMIN_PW})
check("signature needs a reason", r.get("result") == "error", r)
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "grant", "request_id": rid,
                        "reason": "Approved for the access-control demo", "signer": "trailadmin", "password": ADMIN_PW})
check("signed grant applied", r.get("result") == "ok" and r.get("status") == "active", r)
check("player is now in stv-players", "tplayer" in subprocess.run(["getent", "group", "stv-players"], capture_output=True, text=True).stdout)
r = as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW})
check("granted player allowed", r.get("result") == "allowed", r)
# a game process (argv0 as Proton shows it) started after the allowed launch
uid = pwd.getpwnam("tplayer").pw_uid
game = subprocess.Popen(["runuser", "-u", "tplayer", "--", "bash", "-c",
                         r'exec -a "Z:\mnt\games\STVoyagerSteam-Win64-Shipping.exe" sleep 8'])
time.sleep(5)
rows = list(csv.DictReader(open(f"{tmp}/log/access-trail.csv")))
check("authorized game start recorded", any(r["action"] == "game started" for r in rows), [r["action"] for r in rows[-3:]])
game.wait(); time.sleep(4)
rows = list(csv.DictReader(open(f"{tmp}/log/access-trail.csv")))
check("game close recorded", any(r["action"] == "game closed" for r in rows))
# ungated start: no allowed launch first
game = subprocess.Popen(["runuser", "-u", "tplayer", "--", "bash", "-c",
                         r'exec -a "Z:\mnt\games\STVoyagerSteam-Win64-Shipping.exe" sleep 30'])
time.sleep(8)
stopped = game.poll() is not None
rows = list(csv.DictReader(open(f"{tmp}/log/access-trail.csv")))
check("ungated game start recorded and stopped", stopped and any("without passing the gate" in r["action"] for r in rows))
if not stopped: game.kill()
# lockout
for i in range(3):
    r = as_user("tplayer", {"cmd": "launch", "password": "bad"})
check("locked out after 3 wrong passwords", r.get("result") == "locked", r)
r = as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW})
check("right password refused while locked", r.get("result") == "locked", r)
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "unlock", "target": "tplayer",
                        "reason": "Lockout test complete", "signer": "trailadmin", "password": ADMIN_PW})
check("admin clears lockout (signed)", r.get("result") == "ok", r)
r = as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW})
check("allowed again after unlock", r.get("result") == "allowed", r)
# change outside the tool
subprocess.run(["gpasswd", "-a", "vacation", "stv-players"], capture_output=True); time.sleep(12)
rows = list(csv.DictReader(open(f"{tmp}/log/access-trail.csv")))
check("group change made outside the tool recorded", any("outside the access tool" in r["action"] for r in rows))
subprocess.run(["gpasswd", "-d", "vacation", "stv-players"], capture_output=True)
r = as_user("tplayer", {"cmd": "admin_verify", "token": tok})
check("trail verifies", r.get("ok") is True, r)
# restart: chain continues
proc.terminate(); proc.wait(); os.unlink(f"{tmp}/gac.sock"); proc = start()
rows = list(csv.DictReader(open(f"{tmp}/log/access-trail.csv")))
check("restart continues the sequence", [int(r["event_id"][-12:]) for r in rows] == list(range(1, len(rows) + 1)))
out = subprocess.run([sys.executable, daemon_path, "--verify"], env=env, capture_output=True, text=True)
check("command-line verify passes", out.returncode == 0, out.stdout)
check("event IDs follow the standard", all(r["event_id"].startswith("POPOS1-GAC-01-") and len(r["event_id"]) == 26 for r in rows))
check("signed rows carry signer, name and meaning", all(r["signer_name"] and r["meaning"] for r in rows if r["signer"]))
check("anchor copy written", os.listdir(f"{tmp}/anchors"))
# tamper: edit one row in a copy and verify the copy
d = load("gac-daemon")
bad = [dict(r) for r in rows]; bad[3]["result"] = "success" if bad[3]["result"] != "success" else "failed"
ok, findings, _ = d.verify(d.load_config(conf), bad)
check("an edited row is detected", not ok and "edited" in findings[0], findings)
ok, findings, _ = d.verify(d.load_config(conf), rows[:5] + rows[6:])
check("a removed row is detected", not ok and any("gap" in f for f in findings), findings)
ok, findings, _ = d.verify(d.load_config(conf), rows[:-2])
check("removed newest rows detected by the anchors", not ok and any("anchor" in f for f in findings), findings)
proc.terminate(); proc.wait()
subprocess.run(["gpasswd", "-d", "tplayer", "stv-players"], capture_output=True)
print(f"\n{passed} passed, {failed} failed   (test trail kept in {tmp})")
sys.exit(1 if failed else 0)
