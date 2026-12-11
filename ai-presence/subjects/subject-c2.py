#!/usr/bin/env python3
"""Subject C2 1.0 - input actor (no AI) that makes a game decision. AI-presence experiment.

Intended behavior, in one sentence: after a 20-second countdown, create a virtual mouse named
"ai-presence-subject-C2", click the left button once wherever the pointer already is, then remove it.

PT places the pointer on one option of a game event, then keeps his hands off: the decision is made by software alone,
to exercise Game Input Trail 0.4.0's "decision without physical input" flag. Derived from subject C 1.1; the only
changes are the device name, a mouse button (with movement axes declared but never used) instead of the Escape key,
and this text.

Standard library only: it talks to /dev/uinput directly. It sends one key, to whatever window has focus, so click on
the game during the countdown. Ctrl+C during the countdown cancels it with nothing sent. Expected to be found as
AUTOMATION touching the application (virtual input, C3): Medium, not AI.
"""
import datetime as dt
import fcntl
import os
import struct
import sys
import time

VERSION = "1.0"
NAME = b"ai-presence-subject-C2"
UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_RELBIT, UI_DEV_CREATE, UI_DEV_DESTROY = 0x40045564, 0x40045565, 0x40045566, 0x5501, 0x5502
EV_REL, REL_X, REL_Y = 2, 0, 1   # declared so the desktop accepts it as a mouse; the pointer is never moved
EV_SYN, EV_KEY, SYN_REPORT, BTN_LEFT = 0, 1, 0, 0x110
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "actor-log.csv")


def note(action, target, result):
    new = not os.path.exists(LOG)
    with open(LOG, "a") as fh:
        if new:
            fh.write("time,subject,pid,action,target,result\n")
        line = f'{dt.datetime.now():%Y-%m-%d %H:%M:%S},C2,{os.getpid()},{action},"{target}",{result}'
        fh.write(line + "\n")
    print(line)


def event(fd, etype, code, value):
    now = time.time()
    os.write(fd, struct.pack("llHHi", int(now), int((now % 1) * 1e6), etype, code, value))


def main():
    note("start", f"subject C2 {VERSION} (no AI)", "ok")
    try:
        for i in range(20, 0, -1):
            print(f"  pointer on the option, hands off... {i}", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        note("cancel", "countdown", "nothing sent")
        return 0
    try:
        fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
    except OSError as e:
        note("open", "/dev/uinput", f"failed: {e.strerror}")
        return 1
    try:
        fcntl.ioctl(fd, UI_SET_EVBIT, EV_KEY)
        fcntl.ioctl(fd, UI_SET_KEYBIT, BTN_LEFT)
        fcntl.ioctl(fd, UI_SET_EVBIT, EV_REL)
        fcntl.ioctl(fd, UI_SET_RELBIT, REL_X)
        fcntl.ioctl(fd, UI_SET_RELBIT, REL_Y)
        # legacy uinput_user_dev: name[80], id(bustype, vendor, product, version), ff_effects_max, abs arrays
        dev = struct.pack("80sHHHHi", NAME, 0x06, 0x1234, 0x5678, 1, 0) + b"\0" * (4 * 64 * 4)
        os.write(fd, dev)
        fcntl.ioctl(fd, UI_DEV_CREATE)
        note("create", NAME.decode(), "ok")
        time.sleep(2.0)                      # 1.1: 2 s (was 1 s) for the desktop to pass the new keyboard to the game
        event(fd, EV_KEY, BTN_LEFT, 1); event(fd, EV_SYN, SYN_REPORT, 0)
        time.sleep(0.05)
        event(fd, EV_KEY, BTN_LEFT, 0); event(fd, EV_SYN, SYN_REPORT, 0)
        note("click", "left button (once), at the pointer", "sent")
        time.sleep(1.0)
        fcntl.ioctl(fd, UI_DEV_DESTROY)
        note("destroy", NAME.decode(), "ok")
    finally:
        os.close(fd)
    note("end", "subject C2", "ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
