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
  model-client  (1.2) a process holding a connection to the model service's port (MODEL_PORT), checked every second:
                its process chain and its own port number. The model service's accept records in the audit trail
                (key ai-runtime-net) carry the same client port, so the two records join on an exact number.
                auditd can't filter connections by destination port, so this is done here instead (limitation L16).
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

VERSION = "1.2"
OUT_DIR = os.environ.get("AIP_OUT", "/var/log/ai-presence")
SAMPLE_S = 15
HEARTBEAT_S = 300
BIG_MB = 1500
GPU_MIN_MIB = 200
MODELS = "/usr/share/ollama/.ollama/models"
MODEL_PORT = 11434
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


def _sockets_to_port(port):
    """Client-side sockets connected to 127.0.0.1/::1:port, from /proc/net/tcp*: {inode: local_port}."""
    found = {}
    want = f"{port:04X}"
    for table in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(table) as fh:
                next(fh)
                for line in fh:
                    f = line.split()
                    local, remote, state, inode = f[1], f[2], f[3], f[9]
                    if remote.endswith(":" + want) and state in ("01", "02") and inode != "0":   # established / syn-sent
                        found[inode] = int(local.split(":")[1], 16)
        except (OSError, StopIteration, IndexError):
            continue
    return found


def _chain(pid, depth=4):
    out = []
    while pid and pid > 1 and len(out) < depth:
        try:
            with open(f"/proc/{pid}/status") as fh:
                st = dict(l.split(":", 1) for l in fh if ":" in l)
            with open(f"/proc/{pid}/cmdline", "rb") as fh:
                cmd = fh.read().replace(b"\0", b" ").decode(errors="replace").strip()
        except OSError:
            break
        out.append(f"{pid} {cmd[:80] or st.get('Name', '').strip()}")
        pid = int(st.get("PPid", "0").strip() or 0)
    return " <- ".join(out)


def model_clients():
    """Processes holding a connection to the model port: list of row dicts. Scans fds only when such sockets exist."""
    socks = _sockets_to_port(MODEL_PORT)
    if not socks:
        return []
    rows = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            fds = os.listdir(f"/proc/{pid}/fd")
        except OSError:
            continue
        for fd in fds:
            try:
                link = os.readlink(f"/proc/{pid}/fd/{fd}")
            except OSError:
                continue
            if link.startswith("socket:[") and link[8:-1] in socks:
                try:
                    with open(f"/proc/{pid}/status") as fh:
                        st = dict(l.split(":", 1) for l in fh if ":" in l)
                    uid = int(st["Uid"].split()[0])
                    account = pwd.getpwuid(uid).pw_name
                except (OSError, KeyError, ValueError):
                    account = "?"
                port = socks[link[8:-1]]
                rows.append({"kind": "model-client", "pid": int(pid), "account": account,
                             "program": _chain(int(pid), 1).split(" ", 1)[-1].split(" ")[0],
                             "memory_mb": "", "gpu_mib": "",
                             "detail": f"client port {port} -> model port {MODEL_PORT}; chain: {_chain(int(pid))}",
                             "_key": (int(pid), port)})
    return rows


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
    seen_clients = set()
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
            for c in model_clients():
                if c["_key"] not in seen_clients:
                    seen_clients.add(c.pop("_key"))
                    write([c])
            if len(seen_clients) > 5000:
                seen_clients.clear()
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
