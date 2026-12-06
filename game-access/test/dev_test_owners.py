#!/usr/bin/env python3
"""Development test for the data owner role (0.4.0). Needs no root: it drives the access service's decision
logic with stand-in groups, password check and slot locks, and checks who may decide what.
Run:  python3 test/dev_test_owners.py
"""
import importlib.machinery, importlib.util, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
l = importlib.machinery.SourceFileLoader("gac_daemon", os.path.join(HERE, "..", "gac-daemon"))
spec = importlib.util.spec_from_loader(l.name, l); d = importlib.util.module_from_spec(spec); l.exec_module(d)
fails = 0
def check(name, ok, info=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {info}")); fails += 0 if ok else 1

GROUPS = {"stv-players": ["vacation"], "trail-admins": ["trailadmin"], "data-owners": ["towner"]}
d.members = lambda g: list(GROUPS.get(g, []))
d.full_name = lambda u: u
d.subprocess.run = lambda *a, **k: None          # no real group changes

class Fake(d.Service):
    def __init__(self):
        self.cfg = {"ADMINS_GROUP": "trail-admins", "PLAYERS_GROUP": "stv-players", "OWNERS_GROUP": "data-owners",
                    "GAME_NAME": "game", "SAVE_DIR": "/x"}
        self.tokens, self.written, self.origin = {}, [], "local"
        self.st = {"requests": {}, "status": {}, "locked_until": {}, "failures": {}, "slot_state": {}, "released": {},
                   "checkout_files": {}, "groups": {}}
        self.trail = type("T", (), {"save_state": lambda s: None, "path": "/x"})()
    def W(self, *a, **k):
        self.written.append((a, k)); return {"event_id": f"X-{len(self.written)}"}
    def human_users(self): return ["vacation", "trailadmin", "towner", "tplayer"]
    def password_ok(self, u, p, c): return ("ok", 0)
    def set_lock(self, slot, on): self.locked = (slot, on); return (3, [])
    def slot_files(self, slot): return [f"/x/{slot}_a.sav"]

def new_req(S, kind="erase slot", user="vacation", slot="00"):
    rid = f"REQ-{len(S.st['requests']) + 1:03d}"
    S.st["requests"][rid] = {"user": user, "state": "pending", "type": kind, "slot": slot, "reason": "r", "time": "t"}
    return rid
def change(S, who, action, rid="", target=""):
    return S.change(who, {"action": action, "request_id": rid, "target": target, "reason": "test", "signer": who, "password": "p"})

S = Fake()
r = change(S, "trailadmin", "release", new_req(S))
check("administrator may not release a data file", r.get("result") == "denied" and "administrator may not" in r.get("message", ""), r)
check("that refusal is recorded", S.written[-1][0][1] == "release refused" and "separation of duties" in S.written[-1][1]["detail"], S.written[-1:])
rid = new_req(S)
r = change(S, "towner", "release", rid)
check("data owner may release a data file", r.get("result") == "ok", r)
check("the slot is unlocked", getattr(S, "locked", None) == ("00", False))
row = S.written[-1]
check("recorded with the data owner's meaning", row[1].get("meaning", "").startswith("Approved by the data owner"), row)
check("recorded as signed as data owner", "signed as data owner" in row[1].get("detail", ""), row)
r = change(S, "towner", "reject", new_req(S))
check("data owner may reject a data-file request", r.get("result") == "ok" and S.written[-1][1]["meaning"].startswith("Rejected by the data owner"), r)
r = change(S, "trailadmin", "reject", new_req(S))
check("administrator may not reject a data-file request either", r.get("result") == "denied", r)
r = change(S, "towner", "grant", new_req(S, kind="access", user="tplayer"))
check("data owner may not grant application access", r.get("result") == "denied" and "only an administrator" in r.get("message", "").lower(), r)
r = change(S, "towner", "suspend", target="vacation")
check("data owner may not suspend accounts", r.get("result") == "denied", r)
r = change(S, "trailadmin", "grant", new_req(S, kind="access", user="tplayer"))
check("administrator may still grant application access", r.get("result") == "ok", r)
r = change(S, "towner", "release", new_req(S, user="towner"))
check("data owner may not decide on their own request", r.get("result") == "denied" and "own access" in r.get("message", ""), r)
GROUPS["data-owners"].append("trailadmin")
r = change(S, "trailadmin", "release", new_req(S))
check("someone in both groups may not decide on data files", r.get("result") == "denied", r)
GROUPS["data-owners"].remove("trailadmin")
check("data owners can sign in", "towner" in S.signers() and S.role_of("towner") == "data owner")
check("players can't sign in", "vacation" not in S.signers())
S.origin = "remote over SSH from 192.168.0.100"
r = S.change("towner", {"action": "release", "request_id": new_req(S), "reason": "remote test", "signer": "towner", "password": "p"},
             "remote over SSH from 192.168.0.100")
check("data owner may release remotely, recorded as remote", r.get("result") == "ok" and "remote over SSH from 192.168.0.100" in S.written[-1][1]["detail"], S.written[-1:])

print(f"\n{'ALL PASSED' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
