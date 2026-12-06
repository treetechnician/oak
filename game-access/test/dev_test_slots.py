#!/usr/bin/env python3
"""Development test for save-slot protection (0.2.0; data owners 0.4.0). NOT for the home PC: needs root, the throwaway
accounts of dev_test.py plus a data owner towner (member of data-owners; password in GAC_TEST_OWNER_PW), and an ext4 folder for the save files (pass it as the last argument; e.g. a loop-mounted image).
Run:  sudo python3 test/dev_test_slots.py --i-am-on-a-test-machine /tmp/mnt
"""
import csv, json, os, pwd, subprocess, sys, tempfile, time
OWNER_PW = os.environ.get("GAC_TEST_OWNER_PW", "")      # 0.4.0: throwaway data-owner password, set before running
PLAYER_PW = os.environ["GAC_TEST_PLAYER_PW"]  # throwaway test-account passwords, set before running
ADMIN_PW = os.environ["GAC_TEST_ADMIN_PW"]

if "--i-am-on-a-test-machine" not in sys.argv:
    sys.exit("Refusing to run: this test changes accounts, groups and file attributes. Read the header first.")
SAVES = os.path.join(sys.argv[-1], "SaveGames")
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(SAVES, exist_ok=True)
subprocess.run(["chattr", "-R", "-i", SAVES], capture_output=True)
for n in os.listdir(SAVES):
    os.unlink(os.path.join(SAVES, n))
p = pwd.getpwnam("tplayer")
files = ["00_GX_STV_SaveGame_0000.sav", "00_GX_STV_SaveGame_0001.sav", "00_GX_STV_SaveGamePlayer_0000.sav",
         "02_GX_STV_SaveGame_0000.sav", "02_GX_STV_SaveGame_0001.sav", "02_GX_STV_SaveGamePlayer_0000.sav",
         "03_GX_STV_SaveGame_0000.sav", "03_GX_STV_MetaProgression_0000.sav", "GX_STV_SaveGame_0019.sav"]
for n in files:
    with open(os.path.join(SAVES, n), "w") as fh:
        fh.write("v1")
    os.chown(os.path.join(SAVES, n), p.pw_uid, p.pw_gid)
os.chown(SAVES, p.pw_uid, p.pw_gid)
tmp = tempfile.mkdtemp(prefix="gac-slots-"); os.chmod(tmp, 0o755)
conf = os.path.join(tmp, "game-access.conf")
with open(conf, "w") as fh:
    fh.write(f'GAME_NAME="Test game"\nGAME_EXE_MATCH="STVoyagerSteam-Win64-Shipping.exe"\nTRAIL_DIR="{tmp}/log"\n'
             f'STATE_DIR="{tmp}/state"\nSOCKET="{tmp}/gac.sock"\nGRANT_WINDOW_S="15"\nENFORCE="stop"\n'
             f'SAVE_DIR="{SAVES}"\nCAMPAIGN_SLOTS="00,01,02"\n')
subprocess.run(["gpasswd", "-a", "tplayer", "stv-players"], capture_output=True)
daemon = subprocess.Popen([sys.executable, os.path.join(HERE, "..", "gac-daemon")], env=dict(os.environ, GAC_CONF=conf))
for _ in range(50):
    if os.path.exists(f"{tmp}/gac.sock"): break
    time.sleep(0.1)
passed = failed = 0
def check(name, ok, detail=""):
    global passed, failed
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   {detail}")); passed += bool(ok); failed += not ok
def as_user(user, req):
    code = (f"import json,importlib.machinery as m,importlib.util as u; l=m.SourceFileLoader('g',{os.path.join(HERE,'..','gac-gate')!r}); "
            f"s=u.spec_from_loader('g',l); g=u.module_from_spec(s); l.exec_module(g); print(json.dumps(g.ask({req!r}, {tmp + '/gac.sock'!r})))")
    out = subprocess.run(["runuser", "-u", user, "--", sys.executable, "-c", code], capture_output=True, text=True)
    return json.loads(out.stdout or "{}") if out.returncode == 0 else {"error": out.stderr}
def immutable(name):
    out = subprocess.run(["lsattr", os.path.join(SAVES, name)], capture_output=True, text=True).stdout
    return "i" in out.split()[0] if out else False
def user_rm(name):
    return subprocess.run(["runuser", "-u", "tplayer", "--", "rm", "-f", os.path.join(SAVES, name)], capture_output=True).returncode == 0
def user_write(name):
    return subprocess.run(["runuser", "-u", "tplayer", "--", "bash", "-c", f"echo v2 > '{os.path.join(SAVES, name)}'"], capture_output=True).returncode == 0
def trail():
    return list(csv.DictReader(open(f"{tmp}/log/access-trail.csv")))
def game(seconds):
    return subprocess.Popen(["runuser", "-u", "tplayer", "--", "bash", "-c",
                             f'exec -a "Z:\\games\\STVoyagerSteam-Win64-Shipping.exe" sleep {seconds}'])

time.sleep(1)
check("campaign files locked at service start", all(immutable(n) for n in files if n[:2] in ("00", "02")))
check("Q Trials and index files not locked", not immutable("03_GX_STV_SaveGame_0000.sav") and not immutable("GX_STV_SaveGame_0019.sav"))
check("a locked campaign save can't be erased", not user_rm("00_GX_STV_SaveGame_0001.sav"))
check("a locked campaign save can't be overwritten", not user_write("00_GX_STV_SaveGame_0000.sav"))
r = as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW})
check("allowed start lists the campaign slots", r.get("result") == "allowed" and [s["slot"] for s in r.get("slots", [])] == ["00", "01", "02"], r)
r = as_user("tplayer", {"cmd": "checkout", "slot": "02"})
check("slot 02 checked out", r.get("result") == "ok", r)
check("checked-out slot writable (autosave works)", user_write("02_GX_STV_SaveGame_0000.sav") and user_write("02_GX_STV_SaveGamePlayer_0000.sav"))
check("other campaign slot still locked during play", not user_rm("00_GX_STV_SaveGame_0001.sav"))
check("Q Trials save writable during play", user_write("03_GX_STV_SaveGame_0000.sav"))
g = game(6); time.sleep(3)
user_rm("02_GX_STV_SaveGame_0001.sav")          # erase the checked-out campaign during play
g.wait(); time.sleep(4)
rows = trail()
check("erasing the checked-out slot is detected", any("erased while checked out" in r["action"] for r in rows), [r["action"] for r in rows[-4:]])
check("all campaign slots locked again after the game closes", immutable("02_GX_STV_SaveGame_0000.sav") and immutable("00_GX_STV_SaveGame_0000.sav"))
r = as_user("tplayer", {"cmd": "request_release", "slot": "00", "reason": ""})
check("erase request needs a reason", r.get("result") == "error", r)
r = as_user("tplayer", {"cmd": "request_release", "slot": "00", "reason": "Start a new campaign in slot 00"})
rid = r.get("request_id", "")
check("erase request recorded", r.get("result") == "ok" and rid, r)
tok = as_user("tplayer", {"cmd": "admin_login", "admin": "trailadmin", "password": ADMIN_PW}).get("token")
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "grant", "request_id": rid, "reason": "x",
                        "signer": "trailadmin", "password": ADMIN_PW})
check("erase request can't be answered with 'grant'", r.get("result") == "error", r)
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "release", "target": "tplayer", "reason": "x",
                        "signer": "trailadmin", "password": ADMIN_PW})
check("a slot can't be released without a request", r.get("result") == "error", r)
r = as_user("tplayer", {"cmd": "admin_change", "token": tok, "action": "release", "request_id": rid,
                        "reason": "Approved: test of erase control", "signer": "trailadmin", "password": ADMIN_PW})
check("administrator may not release a data file (0.4.0)", r.get("result") == "denied", r)
otok = as_user("tplayer", {"cmd": "admin_login", "admin": "towner", "password": OWNER_PW}).get("token")
r = as_user("tplayer", {"cmd": "admin_change", "token": otok, "action": "release", "request_id": rid,
                        "reason": "Approved: test of erase control", "signer": "towner", "password": OWNER_PW})
check("signed release by the data owner applied", r.get("result") == "ok", r)
check("released slot can be erased", user_rm("00_GX_STV_SaveGame_0001.sav"))
r = as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW})
st = {s["slot"]: s["state"] for s in r.get("slots", [])}
check("gate shows the slot as released", st.get("00") == "released", st)
as_user("tplayer", {"cmd": "checkout", "slot": ""})
g = game(4); g.wait(); time.sleep(4)
rows = trail()
check("released slot closed and relocked after the game", any(r["action"] == "released campaign slot closed" for r in rows)
      and immutable("00_GX_STV_SaveGame_0000.sav"))
check("no 'erased without approval' warning for the approved erase",
      sum("erased while checked out" in r["action"] for r in rows) == 1)
# option B: a new campaign in an empty slot without a checkout, erased in the same session
as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW}); as_user("tplayer", {"cmd": "checkout", "slot": ""})
g = game(8); time.sleep(3)
subprocess.run(["runuser", "-u", "tplayer", "--", "bash", "-c", f"echo new > '{SAVES}/01_GX_STV_SaveGame_0000.sav'"])
time.sleep(3)
check("new campaign in an empty slot can be erased in the same session", user_rm("01_GX_STV_SaveGame_0000.sav"))
g.wait(); time.sleep(4)
check("created-and-erased recorded", any(r["action"] == "campaign created and erased in the same session" for r in trail()))
as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW}); as_user("tplayer", {"cmd": "checkout", "slot": ""})
g = game(6); time.sleep(3)
subprocess.run(["runuser", "-u", "tplayer", "--", "bash", "-c", f"echo new > '{SAVES}/01_GX_STV_SaveGame_0000.sav'"])
g.wait(); time.sleep(4)
check("new campaign kept is recorded and locked", any(r["action"] == "new campaign created in an empty slot" for r in trail())
      and immutable("01_GX_STV_SaveGame_0000.sav"))
r = as_user("tplayer", {"cmd": "launch", "password": PLAYER_PW})
as_user("tplayer", {"cmd": "checkout", "slot": "02"})
check("slot unlocked by a checkout", not immutable("02_GX_STV_SaveGame_0000.sav"))
time.sleep(20)
check("checkout without the game starting is relocked", immutable("02_GX_STV_SaveGame_0000.sav"))
out = subprocess.run([sys.executable, os.path.join(HERE, "..", "gac-daemon"), "--verify"], env=dict(os.environ, GAC_CONF=conf),
                     capture_output=True, text=True)
check("trail verifies", out.returncode == 0, out.stdout)
for r in trail():
    print("   ", r["event_id"][-3:], r["person"], "|", r["action"], "|", r["object"], "|", r["result"], "|", (r["detail"] or r["reason"])[:80])
daemon.terminate(); daemon.wait()
subprocess.run(["chattr", "-R", "-i", SAVES], capture_output=True)
subprocess.run(["gpasswd", "-d", "tplayer", "stv-players"], capture_output=True)
print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
