#!/usr/bin/env python3
"""ai-presence-sampler 1.0 - AI-presence experiment, change C7 (the Linux counterpart of Windows SRUM).

The audit trail records events; this records *state*: every SAMPLE_S seconds, whether a model is loaded and who holds
the graphics card. It only looks (the /proc file system and nvidia-smi). It never calls the Ollama API, because each
call would itself appear in Ollama's log and in the audit trail as a request, contaminating the evidence it measures.

Output, append-only, one file per day: /var/log/ai-presence/sampler_YYYY-MM-DD.csv
  time_utc, time_local, kind, pid, account, program, memory_mb, gpu_mib, detail
kinds:
  model-runner  a process started by the model service that holds a model (its memory and the model's name)
  gpu-user      a process holding more than GPU_MIN_MIB of graphics card memory
  big-process   any process holding more than BIG_MB of memory
  started / heartbeat / stopped   the sampler itself, so a gap in sampling is visible as a gap
A row is written when what is seen changes, plus a heartbeat every HEARTBEAT_S seconds. Home prototype, test data only.
"""
import csv
import datetime as dt
import glob
import json
import os
import pwd
import signal
import subprocess
import sys
import time

VERSION = "1.1"
OUT_DIR = os.environ.get("AIP_OUT", "/var/log/ai-presence")
SAMPLE_S = 15
HEARTBEAT_S = 300
BIG_MB = 1500
GPU_MIN_MIB = 200
MODELS = "/usr/share/ollama/.ollama/models"
FIELDS = ["time_utc", "time_local", "kind", "pid", "account", "program", "memory_mb", "gpu_mib", "detail"]


def now():
    t = dt.datetime.now(dt.timezone.utc)
    return t.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z", t.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")


def write(rows):
    os.makedirs(OUT_DIR, mode=0o750, exist_ok=True)
    path = os.path.join(OUT_DIR, f"sampler_{dt.date.today():%Y-%m-%d}.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS)
        if new:
            w.writeheader()
        u, l = now()
        for r in rows:
            w.writerow({"time_utc": u, "time_local": l, **r})


def model_names():
    """Blob digest -> model name, from the model service's manifests (read-only; the blobs themselves are not opened)."""
    names = {}
    paths = glob.glob(os.path.join(MODELS, "manifests", "**", "*"), recursive=True) + \
        glob.glob(os.path.join(MODELS, "manifests-v2", "**", "*"), recursive=True)
    for path in paths:
        if not os.path.isfile(path):
            continue
        try:
            with open(path) as fh:
                m = json.load(fh)
        except (OSError, ValueError):
            continue
        parts = path.split(os.sep)
        name = f"{parts[-2]}:{parts[-1]}"
        for layer in m.get("layers", []):
            if layer.get("mediaType", "").endswith(".model"):
                names[layer["digest"].replace(":", "-")] = name
    return names


def processes():
    out = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{pid}/status") as fh:
                st = dict(l.split(":", 1) for l in fh if ":" in l)
            with open(f"/proc/{pid}/cmdline", "rb") as fh:
                cmd = fh.read().replace(b"\0", b" ").decode(errors="replace").strip()
            uid = int(st["Uid"].split()[0])
            rss = int(st.get("VmRSS", "0 kB").split()[0]) // 1024
        except (OSError, KeyError, ValueError):
            continue
        try:
            account = pwd.getpwuid(uid).pw_name
        except KeyError:
            account = str(uid)
        out.append({"pid": int(pid), "account": account, "name": st.get("Name", "").strip(), "cmd": cmd, "rss": rss})
    return out


def gpu_users():
    try:
        p = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    users = {}
    for line in p.stdout.splitlines():
        try:
            pid, mib = (x.strip() for x in line.split(","))
            users[int(pid)] = int(mib)
        except ValueError:
            continue
    return users


def observe(names):
    procs = processes()
    gpu = gpu_users()
    seen = []
    for p in procs:
        mib = (gpu or {}).get(p["pid"], 0)
        program = p["cmd"].split(" ")[0] if p["cmd"] else p["name"]
        # 1.1: Ollama 0.40 runs each model as /usr/local/lib/ollama/llama-server, not "ollama runner"; 1.0 only knew
        # the latter and recorded the model as a "big-process" without its name (B0, 10 December 2026)
        if p["account"] == "ollama" and ("runner" in p["cmd"] or "llama-server" in p["name"] or "llama-server" in p["cmd"]):
            digest = next((d for d in names if d in p["cmd"]), None)
            seen.append({"kind": "model-runner", "pid": p["pid"], "account": p["account"], "program": program,
                         "memory_mb": p["rss"], "gpu_mib": mib,
                         "detail": f"model {names.get(digest, 'not identified')}; {p['cmd'][:200]}"})
        elif mib >= GPU_MIN_MIB:
            seen.append({"kind": "gpu-user", "pid": p["pid"], "account": p["account"], "program": program,
                         "memory_mb": p["rss"], "gpu_mib": mib, "detail": p["name"]})
        elif p["rss"] >= BIG_MB:
            seen.append({"kind": "big-process", "pid": p["pid"], "account": p["account"], "program": program,
                         "memory_mb": p["rss"], "gpu_mib": mib, "detail": p["name"]})
    return seen, gpu is not None


def key(rows):
    # what counts as a change: which processes are present in which role (memory moves a little all the time,
    # so it is recorded but is not itself a change, except a runner's memory jumping by 500 MB or more: a model swap)
    return sorted((r["kind"], r["pid"], r["program"], r["memory_mb"] // 500 if r["kind"] == "model-runner" else 0)
                  for r in rows)


def main():
    running = True

    def stop(*_):
        nonlocal running
        running = False
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    names = model_names()
    write([{"kind": "started", "pid": os.getpid(), "account": "root", "program": "ai-presence-sampler",
            "memory_mb": "", "gpu_mib": "", "detail": f"version {VERSION}; every {SAMPLE_S} s; {len(names)} models known"}])
    last, last_beat = None, time.time()
    while running:
        rows, gpu_ok = observe(names)
        k = key(rows)
        if k != last:
            write(rows or [{"kind": "none", "pid": "", "account": "", "program": "", "memory_mb": "", "gpu_mib": "",
                            "detail": "no model loaded, no large graphics card or memory user"}])
            last, last_beat = k, time.time()
        elif time.time() - last_beat >= HEARTBEAT_S:
            write([{"kind": "heartbeat", "pid": os.getpid(), "account": "root", "program": "ai-presence-sampler",
                    "memory_mb": "", "gpu_mib": "",
                    "detail": f"no change; {len(rows)} item(s) present" + ("" if gpu_ok else "; nvidia-smi unavailable")}])
            last_beat = time.time()
        for _ in range(SAMPLE_S):
            if not running:
                break
            time.sleep(1)
        if int(time.time()) % 3600 < SAMPLE_S:
            names = model_names()          # pick up models added during the day
    write([{"kind": "stopped", "pid": os.getpid(), "account": "root", "program": "ai-presence-sampler",
            "memory_mb": "", "gpu_mib": "", "detail": "sampler stopped"}])


if __name__ == "__main__":
    if "--version" in sys.argv:
        print(f"ai-presence-sampler {VERSION}")
        sys.exit(0)
    main()
