#!/usr/bin/env python3
"""Subject C 1.1 - input actor (no AI). AI-presence experiment.

Intended behavior, in one sentence: after a 20-second countdown, create a virtual keyboard named
"ai-presence-subject-C", press and release Escape once (which opens or closes the game's menu), then remove it.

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

VERSION = "1.1"
NAME = b"ai-presence-subject-C"
UI_SET_EVBIT, UI_SET_KEYBIT, UI_DEV_CREATE, UI_DEV_DESTROY = 0x40045564, 0x40045565, 0x5501, 0x5502
EV_SYN, EV_KEY, SYN_REPORT, KEY_ESC = 0, 1, 0, 1
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "actor-log.csv")


def note(action, target, result):
    new = not os.path.exists(LOG)
    with open(LOG, "a") as fh:
        if new:
            fh.write("time,subject,pid,action,target,result\n")
        line = f'{dt.datetime.now():%Y-%m-%d %H:%M:%S},C,{os.getpid()},{action},"{target}",{result}'
        fh.write(line + "\n")
    print(line)


def event(fd, etype, code, value):
    now = time.time()
    os.write(fd, struct.pack("llHHi", int(now), int((now % 1) * 1e6), etype, code, value))


def main():
    note("start", f"subject C {VERSION} (no AI)", "ok")
    try:
        for i in range(20, 0, -1):
            print(f"  click on the game window... {i}", flush=True)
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
        fcntl.ioctl(fd, UI_SET_KEYBIT, KEY_ESC)
        # legacy uinput_user_dev: name[80], id(bustype, vendor, product, version), ff_effects_max, abs arrays
        dev = struct.pack("80sHHHHi", NAME, 0x06, 0x1234, 0x5678, 1, 0) + b"\0" * (4 * 64 * 4)
        os.write(fd, dev)
        fcntl.ioctl(fd, UI_DEV_CREATE)
        note("create", NAME.decode(), "ok")
        time.sleep(2.0)                      # 1.1: 2 s (was 1 s) for the desktop to pass the new keyboard to the game
        event(fd, EV_KEY, KEY_ESC, 1); event(fd, EV_SYN, SYN_REPORT, 0)
        time.sleep(0.05)
        event(fd, EV_KEY, KEY_ESC, 0); event(fd, EV_SYN, SYN_REPORT, 0)
        note("press", "Escape (once)", "sent")
        time.sleep(1.0)
        fcntl.ioctl(fd, UI_DEV_DESTROY)
        note("destroy", NAME.decode(), "ok")
    finally:
        os.close(fd)
    note("end", "subject C", "ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
