#!/usr/bin/env python3
"""Tests for Game Input Trail 0.4.0 (AI-presence change C4). Needs no root, no game and no input devices."""
import collections, importlib.machinery, importlib.util, os
from evdev import ecodes

HERE = os.path.dirname(os.path.abspath(__file__))
l = importlib.machinery.SourceFileLoader("rec", os.path.join(HERE, "..", "game-trail-recorder"))
s = importlib.util.spec_from_loader("rec", l); rec = importlib.util.module_from_spec(s); l.exec_module(rec)
ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS  " if cond else "FAIL  ") + name)


class Dev:
    def __init__(self, keys, path="/dev/input/event99"):
        self.k, self.path, self.name = keys, path, "test"

    def capabilities(self):
        return {ecodes.EV_KEY: self.k} if self.k else {}


check("a one-key device (subject C's Escape keyboard) is read as other input, not ignored",
      rec.kind(Dev([ecodes.KEY_ESC])) == "other input (1 key: ESC)")
check("a full keyboard is still a keyboard", rec.kind(Dev([ecodes.KEY_A, ecodes.KEY_Z])) == "keyboard")
check("a mouse is still a mouse", rec.kind(Dev([ecodes.BTN_LEFT])) == "mouse")
check("a device with no keys or buttons is not read (and is noted by scan_devices)", rec.kind(Dev([])) is None)

S = rec.Session.__new__(rec.Session)
out = []
S.write = lambda ts, ev, dev, det: out.append((ts, ev, det))
S.physical_times, S.last_virtual = collections.deque([100.0, 200.3], maxlen=2000), None
S.check_decision(203, "decision", "a")
check("a decision 2.7 s after a physical click is not flagged", not out)
S.check_decision(200, "decision", "b")
check("a click 0.3 s after a whole-second decision time counts (the game logs whole seconds)", not out)
S.last_virtual = 299.5
S.check_decision(300, "dialogue choice", "c")
check("a choice with no physical input for 100 s is flagged", len(out) == 1 and out[0][1] == "decision without physical input")
check("the flag says when the last virtual-device input was", "last virtual-device input: 0.5 s before" in out[0][2])
S.check_decision(207, "decision", "d")
check("a decision 6.7 s after the last click is flagged (window 6 s)", len(out) == 2 and "6.7 s before" in out[1][2])

out.clear()
S.physical_times, S.last_virtual = collections.deque([100.0], maxlen=2000), 400.333
S.check_decision(400, "decision", "e")
check("0.4.1: input within the logged second is reported as after it, never as a negative 'before' (p3d)",
      out and "0.3 s after the logged second" in out[0][2] and "-0." not in out[0][2])

print("\nALL PASSED" if ok else "\nSOME FAILED")
