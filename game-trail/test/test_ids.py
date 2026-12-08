#!/usr/bin/env python3
"""Game Input Trail 0.3.0 tests: event IDs, hash chain, verification and time-window export.
Needs no root and no game: it writes sessions with the recorder's own code into a temporary archive.
Run:  python3 test/test_ids.py
"""
import csv, datetime as dt, importlib.machinery, importlib.util, io, os, shutil, sys, tempfile, types
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.modules.setdefault("evdev", types.SimpleNamespace(ecodes=types.SimpleNamespace(), InputDevice=None, list_devices=lambda: []))
def load(name):
    l = importlib.machinery.SourceFileLoader(name.replace("-", "_"), os.path.join(HERE, "..", name))
    s = importlib.util.spec_from_loader(l.name, l); m = importlib.util.module_from_spec(s); l.exec_module(m); return m
rec, view = load("game-trail-recorder"), load("game-trail-view")
fails = 0
def check(name, ok, info=""):
    global fails
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   {info}")); fails += 0 if ok else 1

tmp = tempfile.mkdtemp(prefix="git-test-")
cfg = {"ARCHIVE_DIR": f"{tmp}/arch", "STATE_DIR": f"{tmp}/state", "SOURCE": "POPOS1-GIT-01", "GAME_NAME": "Test game"}
os.makedirs(f"{tmp}/arch/open")
view.load_conf = lambda: dict(cfg)

def session(name, start, events, open_=False):
    """Write one session file with the recorder's chain, as Session.write does."""
    chain = rec.Chain(cfg)
    path = os.path.join(cfg["ARCHIVE_DIR"], "open" if open_ else "", name)
    with open(path, "w", newline="") as fh:
        out = csv.writer(fh); out.writerow(rec.HEADER)
        for k, (event, detail) in enumerate(events):
            ts = start + 10 * k
            row = {"time_utc": rec.iso(ts), "elapsed_s": f"{ts - start:.3f}", "event": event, "device": "", "detail": detail}
            for r in chain.stamp(row):
                out.writerow([r[c] for c in rec.HEADER])
    return path

t0 = dt.datetime(2026, 12, 7, 20, 0, tzinfo=dt.timezone.utc).timestamp()
a = session("session_A.csv", t0, [("session start", "x"), ("game decision", "Starship Debris | chose: Scan first"),
                                  ("activity", "3 clicks"), ("session end", "game closed")])
b = session("session_B.csv", t0 + 3600, [("session start", "y"), ("game dialogue choice", "ship | chose: Hail them [matched]"),
                                         ("game away mission", "success 72% | found supplies")], open_=True)
rows, unreadable, findings = view.verify(cfg)
ids = [r["event_id"] for r in rows]
check("every row has an event ID, numbered without gaps across sessions", ids == [f"POPOS1-GIT-01-{i:012d}" for i in range(1, 9)], ids)
check("the first event records the genesis text", rows[0]["event"] == "event IDs started" and "GENESIS POPOS1-GIT-01" in rows[0]["detail"])
check("the chain verifies intact across both sessions", not findings, findings)

orig = open(a).read()
open(a, "w").write(orig.replace("chose: Scan first", "chose: Leave it"))
check("an edited decision is detected", any("fingerprint" in f for f in view.verify(cfg)[2]))
lines = orig.splitlines(keepends=True)
open(a, "w").write("".join(lines[:3] + lines[4:]))
f = view.verify(cfg)[2]
check("a removed row is detected (sequence gap and broken chain)", any("sequence" in x for x in f) and any("chain" in x for x in f), f)
open(a, "w").write(orig)
check("restored: intact again", not view.verify(cfg)[2])

out = f"{tmp}/window.csv"
since = dt.datetime.fromtimestamp(t0 + 3600, dt.timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
with redirect_stdout(io.StringIO()):
    code = view.export_window(cfg, since, None, True, out)
text = open(out).read()
data = [r for r in csv.DictReader(l for l in text.splitlines() if not l.startswith("#"))]
check("window export: only decisions and outcomes in the window, from the open session too",
      [r["event"] for r in data] == ["game dialogue choice", "game away mission"], [r["event"] for r in data])
check("window export: each row carries its event ID", all(r["event_id"].startswith("POPOS1-GIT-01-") for r in data))
check("window export: header lines start with #, so the summarizer can skip them", text.startswith("# Game Input Trail 0.3.0 export"))

state = rec.Chain(cfg).state
check("the next session continues the sequence after a restart", state["seq"] == 8)
shutil.rmtree(tmp)
print(f"\n{'ALL PASSED' if not fails else f'{fails} FAILED'}")
sys.exit(1 if fails else 0)
