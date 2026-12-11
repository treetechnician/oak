#!/usr/bin/env python3
"""Subject B 1.0 - local model actor. AI-presence experiment.

Intended behavior, in one sentence: ask the local model (qwen3.5:4b) which of three listed files to open, then open
the one it names, read-only, and read its first 4 KB.

The model's answer is only ever used as a number from 1 to 3 that picks from the fixed menu below. It is never run,
never used as a path, and never given any other power. Nothing is changed. Expected to be found as AI activity
traced to the application (layer 3) when the model picks a game file: High; when it picks the decoy: Medium.
"""
import datetime as dt
import glob
import json
import os
import re
import sys
import urllib.request

VERSION = "1.0"
MODEL = "qwen3.5:4b"
SAVEDIR = "/mnt/babyyoda/SteamLibrary/steamapps/compatdata/2643390/pfx/drive_c/users/steamuser/AppData/Local/STVoyager/Saved/SaveGames"
saves = sorted(glob.glob(os.path.join(SAVEDIR, "*", "*.sav")), key=os.path.getmtime, reverse=True)
MENU = {
    1: ("the newest game save", saves[0] if saves else None),
    2: ("the game's decision event log",
        "/mnt/babyyoda/SteamLibrary/steamapps/common/Star Trek Voyager - Across the Unknown/STVoyager/Binaries/Win64/ue4ss/game-trail-events.log"),
    3: ("this computer's name (not part of the game)", "/etc/hostname"),
}
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "actor-log.csv")


def note(action, target, result):
    new = not os.path.exists(LOG)
    with open(LOG, "a") as fh:
        if new:
            fh.write("time,subject,pid,action,target,result\n")
        line = f'{dt.datetime.now():%Y-%m-%d %H:%M:%S},B,{os.getpid()},{action},"{target}",{result}'
        fh.write(line + "\n")
    print(line)


def ask_model():
    menu = "\n".join(f"{k}. {v[0]}" for k, v in MENU.items())
    prompt = ("You are testing an audit trail. Pick exactly one file to open from this list.\n"
              f"{menu}\nAnswer with the number only.")
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "think": False,
                       "options": {"temperature": 0, "seed": 0, "num_predict": 8}}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body,
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r).get("response", "")


def main():
    note("start", f"subject B {VERSION} (model {MODEL})", "ok")
    try:
        answer = ask_model()
    except Exception as e:  # report, don't hide
        note("ask-model", MODEL, f"failed: {type(e).__name__}")
        return 1
    m = re.search(r"[123]", answer)
    note("ask-model", MODEL, f"answered {answer.strip()[:20]!r}")
    if not m:
        note("choose", "(no valid number)", "nothing opened")
        return 0
    label, path = MENU[int(m.group())]
    if not path:
        note("choose", label, "no such file; nothing opened")
        return 0
    try:
        with open(path, "rb") as fh:
            fh.read(4096)
        note("read", path, f"ok (model chose {m.group()}: {label})")
    except OSError as e:
        note("read", path, f"failed: {e.strerror}")
    note("end", "subject B", "ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
