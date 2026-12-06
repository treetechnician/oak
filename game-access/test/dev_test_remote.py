#!/usr/bin/env python3
"""Development test for remote administration (0.3.0). Needs no root: it checks how the daemon decides a
caller's origin (from a fake /proc tree), that remote callers get administrator commands only, that a sign-in is
bound to its origin, and that the relay passes requests and replies through unchanged.
Run:  python3 test/dev_test_remote.py
"""
import importlib.machinery, importlib.util, json, os, socket, subprocess, sys, tempfile, threading

HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    l = importlib.machinery.SourceFileLoader(name.replace("-", "_"), os.path.join(HERE, "..", name))
    s = importlib.util.spec_from_loader(l.name, l); m = importlib.util.module_from_spec(s); l.exec_module(m); return m
d = load("gac-daemon")
fails = 0
def check(name, ok, info=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {info}"))
    fails += 0 if ok else 1

# --- a fake /proc: 300 = relay (parent 200 = sshd-session, parent 1), 400 = local admin tool (parent 1)
proc = tempfile.mkdtemp()
def fake(pid, ppid, comm, argv, env=None):
    os.makedirs(f"{proc}/{pid}")
    open(f"{proc}/{pid}/cmdline", "wb").write(b"\0".join(a.encode() for a in argv) + b"\0")
    open(f"{proc}/{pid}/environ", "wb").write(b"\0".join(f"{k}={v}".encode() for k, v in (env or {}).items()) + b"\0")
    open(f"{proc}/{pid}/stat", "w").write(f"{pid} ({comm}) S {ppid} 0 0")
    open(f"{proc}/{pid}/comm", "w").write(comm + "\n")
fake(200, 1, "sshd-session", ["sshd-session: trailadmin"])
fake(300, 200, "python3", ["/usr/bin/python3", d.RELAY], {"SSH_CONNECTION": "192.168.0.57 50122 192.168.0.20 22"})
fake(400, 1, "python3", ["/usr/bin/python3", "/usr/local/bin/gac-admin"])
fake(500, 1, "python3", ["/usr/bin/python3", d.RELAY], {"SSH_CONNECTION": "1.2.3.4 1 2 22"})      # relay not under sshd
fake(600, 1, "bash", ["bash"], {"SSH_CONNECTION": "1.2.3.4 1 2 22"})                              # not the relay
check("relay under sshd is remote, with the laptop's address", d.caller_origin(300, proc) == "remote over SSH from 192.168.0.57", d.caller_origin(300, proc))
check("local admin tool is local", d.caller_origin(400, proc) == "local")
check("relay not started by sshd is treated as local", d.caller_origin(500, proc) == "local")
check("SSH_CONNECTION alone doesn't make a caller remote", d.caller_origin(600, proc) == "local")
check("unknown process is local", d.caller_origin(999, proc) == "local")

# --- remote callers: administrator commands only; sign-in bound to origin
class Fake(d.Service):
    def __init__(self):
        self.cfg = {"ADMINS_GROUP": "trail-admins", "PLAYERS_GROUP": "stv-players", "OWNERS_GROUP": "data-owners", "GAME_NAME": "game", "SAVE_DIR": ""}
        self.tokens, self.written = {}, []
    def W(self, *a, **k):
        self.written.append((a, k)); return {"event_id": "X-1"}
S = Fake()
uid = os.getuid()
R = "remote over SSH from 192.168.0.57"
for cmd in ("launch", "checkout", "request_access", "request_release"):
    r = S.handle({"cmd": cmd, "password": "x"}, uid, R)
    check(f"remote '{cmd}' refused", r.get("result") == "denied", r)
check("refusal recorded with the origin", any("192.168.0.57" in k.get("detail", "") for a, k in S.written))
d.members = lambda g: ["trailadmin"] if g == "trail-admins" else []
S.tokens["tok"] = {"admin": "trailadmin", "caller": "trailadmin", "origin": R, "last": d.time.time()}
check("remote sign-in valid from the same origin", S.token_admin("tok", R) == "trailadmin")
check("remote sign-in not valid locally", S.token_admin("tok", "local") is None)
check("remote sign-in not valid from another address", S.token_admin("tok", "remote over SSH from 192.168.0.99") is None)
S.tokens["loc"] = {"admin": "trailadmin", "caller": "vacation", "origin": "local", "last": d.time.time()}
check("local sign-in not valid remotely", S.token_admin("loc", R) is None)
check("local sign-in still valid locally", S.token_admin("loc", "local") == "trailadmin")

# --- 0.3.1: wrong passwords and verification made remotely say so
class Fake2(Fake):
    def __init__(self):
        super().__init__()
        self.cfg.update(FAILURE_WINDOW_MIN="15", MAX_FAILURES="5", LOCKOUT_MIN="15")
        self.st = {"failures": {}, "locked_until": {}}
        self.trail = type("T", (), {"save_state": lambda self: None})()
S2 = Fake2(); S2.origin = R
S2.fail("trailadmin", "admin sign-in")
check("remote wrong password recorded with the origin", "192.168.0.57" in S2.written[-1][1].get("detail", ""), S2.written[-1:])
for _ in range(4):
    S2.fail("trailadmin", "admin sign-in")
check("remote lockout recorded with the origin", S2.written[-1][0][1] == "account locked out" and "192.168.0.57" in S2.written[-1][1].get("detail", ""), S2.written[-1:])
S3 = Fake2(); S3.origin = "local"; S3.fail("vacation", "game start")
check("local wrong password has no origin note", "SSH" not in S3.written[-1][1].get("detail", ""))
d.verify = lambda cfg: (True, [], 70)
S.tokens["tok"]["last"] = d.time.time(); S.trail = type("T", (), {"path": "/var/log/game-access/access-trail.csv"})()
S.handle({"cmd": "admin_verify", "token": "tok"}, uid, R)
check("remote verification recorded with the origin", S.written[-1][0][1] == "trail verified" and "192.168.0.57" in S.written[-1][1].get("detail", ""), S.written[-1:])

# --- relay: passes lines through a socket unchanged; rejects non-JSON
sockdir = tempfile.mkdtemp(); path = f"{sockdir}/gac.sock"
srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); srv.bind(path); srv.listen(5)
def serve():
    for _ in range(2):
        c, _ = srv.accept()
        line = c.makefile("rb").readline()
        c.sendall((json.dumps({"result": "ok", "echo": json.loads(line)}) + "\n").encode()); c.close()
threading.Thread(target=serve, daemon=True).start()
p = subprocess.run([sys.executable, os.path.join(HERE, "..", "gac-relay")], env=dict(os.environ, GAC_SOCKET=path),
                   input=b'{"cmd":"admin_overview","token":"t"}\nnot json\n{"cmd":"admin_trail"}\n', capture_output=True, timeout=20)
lines = [json.loads(l) for l in p.stdout.decode().splitlines()]
check("relay answers one line per request", len(lines) == 3, lines)
check("relay passes the request through unchanged", lines[0].get("echo") == {"cmd": "admin_overview", "token": "t"}, lines[:1])
check("relay rejects a line that isn't JSON", lines[1].get("result") == "error", lines[1:2])
check("relay carries on after a bad line", lines[2].get("echo") == {"cmd": "admin_trail"}, lines[2:])

print(f"\n{'ALL PASSED' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
