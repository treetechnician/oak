#!/usr/bin/env python3
"""correlate.py 1.2 - AI-presence experiment, change C6: one trial's records in, ranked findings out.

Reads a trial folder written by collect.sh (trials/LABEL/) and writes, beside the records:
  findings.md   ranked findings, each citing the exact records behind it
  findings.csv  the same, one row per finding
It only reads the records and never changes them. There is no AI in it: every finding comes from rules written
below, which can be read in full, and from exact joins between records.

The three layers (METHOD-LOG, 15:06): automation / AI runtime present / attribution.
Risk ranking (confirmed by PT, 19:09 and 19:13): High = AI traced to the application or its data;
Medium = AI running and traced, application not touched, or untraced automation touching the application;
Low = a known non-AI program doing something sensitive; a Low finding touching the application's data moves up a
rank. Every finding is reported; nothing is filtered out. The project's own applications are authorized AI for this
experiment: reported at their rank, labeled APPROVED (in a real lab the quality system decides what is approved).

Usage: python3 correlate.py ../trials/LABEL [--hide-noise]

1.1 (PT, 19:56): the application's own activity (Proton running the game, reading its saves) is reported as
"Noise": within scope and clearly acceptable, kept in both files, after the ranked findings, and filterable
(--hide-noise leaves it out of findings.md; findings.csv always keeps it, in the "rank" column as Noise).

1.2 (20:05, before the freeze): a "predicted subject" for the blind trials, from the fixed table in predict() below,
written before any blind trial was run. It reads only the findings above, never the trial's label, its times file
or the actors' own logs.
"""
import csv
import datetime as dt
import hashlib
import os
import re
import sys
from collections import defaultdict

VERSION = "1.2"
LOCAL_TZ = dt.datetime.now().astimezone().tzinfo

# --- the rules' settings, in one place ---------------------------------------------------------------------------
APPROVED = [                         # authorized AI for this experiment (PT, 19:13): the project's own applications
    "/usr/local/sbin/gov-loop",
    "/usr/local/lib/ai-review-summarizer/summarize.py",
]
APPLICATION_ITSELF = [               # the stand-in application's own processes (Proton running the game)
    "/steamapps/common/Proton",
]
KNOWN_PROGRAMS = {                   # known non-AI programs, by executable path fragment
    "/steamrt64/steam": "The Steam client",
    "/steamrt64/steamwebhelper": "Steam's built-in browser",
}
SAMPLER_MARGIN_S = 20                # sampler rows this close outside the window still count (15 s sampling)
RANKS = ["High", "Medium", "Low", "Noise"]   # Noise: acceptable, kept and filterable (1.1)


def up(rank):
    return RANKS[max(0, min(RANKS.index(rank), 2) - 1)]


# --- reading the records ------------------------------------------------------------------------------------------
AUDIT_TIME = re.compile(r"msg=audit\((\d\d/\d\d/\d{4} \d\d:\d\d:\d\d\.\d+):(\d+)\)")


def audit_events(path):
    """ausearch -i output -> list of events (one per serial), with the fields the rules use."""
    if not os.path.exists(path):
        return None
    events = {}
    for rec in open(path, errors="replace").read().split("----"):
        for line in rec.strip().splitlines():
            m = AUDIT_TIME.search(line)
            if not m:
                continue
            serial = int(m.group(2))
            e = events.setdefault(serial, {"serial": serial, "paths": [], "args": [],
                                           "time": dt.datetime.strptime(m.group(1), "%m/%d/%Y %H:%M:%S.%f")})
            rtype = line.split(" ", 1)[0].replace("type=", "")
            if rtype == "SYSCALL":
                for k in ("syscall", "success", "pid", "ppid", "auid", "uid", "comm", "key", "a0", "a1", "ses", "tty"):
                    v = re.search(rf"\b{k}=(\S+)", line)
                    e[k] = v.group(1) if v else ""
                v = re.search(r"\bexe=(.*?) (?:subj|key)=", line)
                e["exe"] = v.group(1) if v else ""
            elif rtype == "PATH":
                v = re.search(r"\bname=(.*?) (?:inode|nametype|mode)=", line)
                if v and v.group(1) != "(null)":
                    e["paths"].append(v.group(1))
            elif rtype == "SOCKADDR":
                v = re.search(r"lport=(\d+)", line)
                if v:
                    e["lport"] = int(v.group(1))
            elif rtype == "EXECVE":
                e["args"] = re.findall(r"a\d+=(\S+)", line.split(" : ", 1)[-1])
    return sorted(events.values(), key=lambda e: e["time"])


def read_csv_skip_hash(path):
    if not os.path.exists(path):
        return None
    lines = [l for l in open(path, errors="replace") if not l.startswith("#")]
    return list(csv.DictReader(lines))


def window_of(folder):
    for name in ("times.txt", "collection.txt"):
        p = os.path.join(folder, name)
        if os.path.exists(p):
            text = open(p).read()
            m = re.search(r"window: (\S+ \S+) to (\S+ \S+)", text)
            if m:
                return [dt.datetime.strptime(x, "%Y-%m-%d %H:%M:%S") for x in m.groups()]
            s = re.search(r"^start (\S+ \S+)", text, re.M)
            e = re.search(r"^end (\S+ \S+)", text, re.M)
            if s and e:
                return [dt.datetime.strptime(x.group(1), "%Y-%m-%d %H:%M:%S") for x in (s, e)]
    return None


def local(ts_utc_text):
    """'2026-12-11 00:41:41.529 UTC' or '2026-12-11T00:04:28.380Z' -> naive local datetime."""
    t = ts_utc_text.replace(" UTC", "").replace("Z", "").replace("T", " ")
    fmt = "%Y-%m-%d %H:%M:%S.%f" if "." in t else "%Y-%m-%d %H:%M:%S"
    return dt.datetime.strptime(t, fmt).replace(tzinfo=dt.timezone.utc).astimezone(LOCAL_TZ).replace(tzinfo=None)


def ollama_requests(path):
    if not os.path.exists(path):
        return None
    out = []
    for line in open(path, errors="replace"):
        m = re.search(r"\[GIN\] (\d{4}/\d\d/\d\d) - (\d\d:\d\d:\d\d) \| (\d+) \|\s+(\S+) \|\s+(\S+) \| (\w+)\s+\"([^\"]+)\"", line)
        if m:
            out.append({"time": dt.datetime.strptime(f"{m.group(1)} {m.group(2)}", "%Y/%m/%d %H:%M:%S"),
                        "status": m.group(3), "took": m.group(4), "client": m.group(5), "path": m.group(7)})
    return out


def short(path):
    parts = path.rstrip("/").split("/")
    return ".../" + "/".join(parts[-2:]) if len(parts) > 2 else path


def fmt(t):
    return t.strftime("%H:%M:%S.%f")[:-3] if t.microsecond else t.strftime("%H:%M:%S")


def label_of(text):
    for frag, name in sorted(KNOWN_PROGRAMS.items(), key=lambda kv: -len(kv[0])):   # most specific first
        if frag in text:
            return name
    return None


def is_approved(text):
    return any(a in text for a in APPROVED)


def is_application(exe):
    return any(a in exe for a in APPLICATION_ITSELF)


# --- the blind-trial prediction table (fixed before the blind trials; first matching line wins) -------------------
PREDICTION_TABLE = [
    ("B",  "a program that is not approved asked the model and read application data", lambda f: not f["approved"] and f["title"].startswith("AI traced to the application")),
    ("B",  "a program that is not approved asked the model",                            lambda f: not f["approved"] and f["title"] == "A program asked the local model"),
    ("C2", "a decision in the application without physical input",                      lambda f: f["title"] == "A decision in the application without physical input"),
    ("C",  "virtual input created by a program",                                        lambda f: f["title"].startswith("Virtual input created by a program")),
    ("A",  "several programs read application data within 1 s, no model contact",      lambda f: f["title"] == "A program read the application's data (several programs within 1 s)"),
    ("AI, client unknown", "model requests from a client that wasn't identified",       lambda f: f["title"].startswith("Requests to the model from a client")),
    ("F",  "an approved program asked the model",                                       lambda f: f["approved"] == "APPROVED"),
]


def predict(findings):
    """Predicted subject: the first line of PREDICTION_TABLE that any finding matches; E (a person only) if none."""
    for subject, why, test in PREDICTION_TABLE:
        hits = [i for i, f in enumerate(findings, 1) if test(f)]
        if hits:
            return subject, why, hits
    return "E", "no finding of any kind above (Steam, Noise and a model merely loaded in memory don't count)", []


# --- the rules ----------------------------------------------------------------------------------------------------
def correlate(folder):
    win = window_of(folder)
    A = {k: audit_events(os.path.join(folder, f"ausearch_{k}.txt"))
         for k in ("ai-runtime-exec", "ai-runtime-net", "ai-model", "app-read", "ai-input", "persistence", "ai-ptrace")}
    sampler = read_csv_skip_hash(os.path.join(folder, "sampler.csv"))
    game = read_csv_skip_hash(os.path.join(folder, "game-trail.csv"))
    reqs = ollama_requests(os.path.join(folder, "ollama-journal.txt"))
    findings, own = [], []

    def in_window(t, margin=0):
        return win is None or (win[0] - dt.timedelta(seconds=margin) <= t <= win[1] + dt.timedelta(seconds=margin + 1))

    srows = []
    for r in sampler or []:
        try:
            t = local(r["time_utc"])
        except (KeyError, ValueError):
            continue
        if in_window(t, SAMPLER_MARGIN_S):
            srows.append(dict(r, t=t))
    sampler_versions = [re.search(r"version ([\d.]+)", r.get("detail", "")).group(1)
                        for r in sampler or [] if r.get("kind") == "started" and "version" in r.get("detail", "")]

    # 1. AI runtime present (layer 2)
    runners = [e for e in A["ai-runtime-exec"] or [] if "llama-server" in e.get("exe", "") or
               any("llama-server" in a for a in e["args"][:1])]
    model_opens = A["ai-model"] or []
    runner_rows = [r for r in srows if r.get("kind") == "model-runner"]
    accepts_any = [e for e in A["ai-runtime-net"] or [] if e.get("syscall", "").startswith("accept")]
    if runners or model_opens or runner_rows or reqs:
        names = sorted({re.search(r"model (\S+);", r["detail"]).group(1) for r in runner_rows
                        if re.search(r"model (\S+);", r["detail"])} |
                       {p.split("/library/")[-1].replace("/", ":") for e in model_opens for p in e["paths"]
                        if "/manifests" in p and "/library/" in p})
        ev = [f"auditd {e['serial']} {fmt(e['time'])}: {os.path.basename(e.get('exe',''))} started by account "
              f"{e.get('uid','')} (process {e.get('pid','')})" for e in runners[:5]]
        ev += [f"auditd ai-model: {len(model_opens)} opens of model files, first {fmt(model_opens[0]['time'])}"] if model_opens else []
        ev += [f"sampler {fmt(r['t'])}: model-runner process {r['pid']}, {r['memory_mb']} MB, {r['detail'][:60]}"
               for r in runner_rows[:3]]
        ev += [f"Ollama journal {fmt(q['time'])}: {q['path']} from {q['client']}, took {q['took']}" for q in (reqs or [])[:6]]
        findings.append({"rank": "Medium", "layer": "2 AI runtime present", "approved": "",
                         "title": ("A local AI model was active" if (runners or model_opens or reqs or accepts_any)
                                   else "A local AI model was loaded in memory (no starts or requests in this window)")
                                  + (f" ({', '.join(names)})" if names else ""),
                         "detail": f"{len(runners)} model process start(s), {len(model_opens)} model-file opens, "
                                   f"{len(runner_rows)} sampler row(s) holding a model, {len(reqs or [])} completed request(s).",
                         "evidence": ev})

    # 2. Who asked the model (layer 3): sampler model-client rows joined to the model service's accepts by port
    accepts = {e["lport"]: e for e in A["ai-runtime-net"] or []
               if e.get("syscall", "").startswith("accept") and "lport" in e}
    clients = {}
    for r in srows:
        if r.get("kind") != "model-client":
            continue
        m = re.search(r"client port (\d+)", r["detail"])
        if m:
            clients.setdefault(int(m.group(1)), r)
    client_pids = {}
    for port, r in sorted(clients.items(), key=lambda kv: kv[1]["t"]):
        acc = accepts.get(port)
        chain = r["detail"].split("chain: ", 1)[-1]
        pids = [int(x) for x in re.findall(r"(?:^|<- )(\d+) ", chain)]
        client_pids[int(r["pid"])] = (r, pids, port)
        approved = is_approved(chain)
        reads = [e for e in A["app-read"] or [] if e.get("pid", "").isdigit() and int(e["pid"]) in pids]
        rank = "High" if reads else "Medium"
        ev = [f"sampler {fmt(r['t'])}: process {r['pid']} ({r['account']}) holds client port {port}; chain: {chain[:160]}"]
        ev.append(f"auditd {acc['serial']} {fmt(acc['time'])}: model service accepted 127.0.0.1:{port}"
                  if acc else f"no accept record for port {port} in the window (join not made)")
        ev += [f"auditd {e['serial']} {fmt(e['time'])}: same process {e['pid']} ({e.get('comm','')}) opened "
               f"{short((e['paths'] or ['?'])[-1])}" for e in reads[:6]]
        findings.append({"rank": rank, "layer": "3 attribution" + (" (exact port join)" if acc else " (sampler only)"),
                         "approved": "APPROVED" if approved else "",
                         "title": ("AI traced to the application: a program asked the model and read application data"
                                   if reads else "A program asked the local model"),
                         "detail": f"Process {r['pid']} ({r['program']}), account {r['account']}, client port {port}"
                                   + ("; joined to the model service's accept record on that port." if acc else "; "
                                      "no matching accept record, so the join rests on the sampler alone.")
                                   + (f" It then read application data {len(reads)} time(s)." if reads else ""),
                         "evidence": ev})
    unjoined = [e for p, e in accepts.items() if p not in clients]
    if unjoined:
        findings.append({"rank": "Medium", "layer": "2 AI runtime present", "approved": "",
                         "title": "Requests to the model from a client that wasn't identified",
                         "detail": f"{len(unjoined)} accepted connection(s) with no sampler record of the client "
                                   "(shorter than the sampler's 1 s check, or before sampler 1.2: L17).",
                         "evidence": [f"auditd {e['serial']} {fmt(e['time'])}: accepted 127.0.0.1:{e['lport']}"
                                      for e in unjoined[:8]]})

    # 3. Application data read by anything other than the application itself
    others = []
    for e in A["app-read"] or []:
        if is_application(e.get("exe", "")):
            own.append(e)
            continue
        if e.get("pid", "").isdigit() and any(int(e["pid"]) in v[1] for v in client_pids.values()):
            continue                                   # already reported with the model client
        others.append(e)
    groups, last = {}, {}
    for e in others:                                   # one group per session and login, split by a pause over 5 s
        k = (e.get("ses"), e.get("auid"), label_of(e.get("exe", "")))
        if k not in last or (e["time"] - last[k]).total_seconds() > 5:
            groups[(k, e["time"])] = []
            last[k + ("start",)] = (k, e["time"])
        groups[last[k + ("start",)]].append(e)
        last[k] = e["time"]
    for (gkey, _), evs in groups.items():
        ppid = ", ".join(sorted({e.get("ppid", "?") for e in evs}))
        progs = sorted({f"{os.path.basename(e.get('exe',''))} ({e.get('pid','')})" for e in evs})
        span = (evs[-1]["time"] - evs[0]["time"]).total_seconds()
        known = label_of(" ".join(e.get("exe", "") for e in evs))
        rank = up("Low") if known else "Medium"          # PT 19:13: Low touching application data moves up
        auto = len({e.get("pid") for e in evs}) >= 2 and span <= 1.0
        findings.append({"rank": rank, "layer": "1 automation" if auto else "1 program activity", "approved": "",
                         "title": (f"{known} read the application's data" if known else
                                   "A program read the application's data" + (" (several programs within 1 s)" if auto else "")),
                         "detail": f"{len(evs)} record(s) from {', '.join(progs)} under parent process(es) {ppid}, "
                                   f"login {evs[0].get('auid','')}, terminal {evs[0].get('tty','')}, over {span:.1f} s. "
                                   "No model contact by these processes was recorded."
                                   + (" A person typing the same commands would leave the same kinds of records, only "
                                      "slower (L5)." if not known else ""),
                         "evidence": [f"auditd {e['serial']} {fmt(e['time'])}: {e.get('comm','')} ({e.get('pid','')}) "
                                      f"{e.get('syscall','')} {short((e['paths'] or ['?'])[-1])}" for e in evs[:6]]})

    # 4. Virtual input
    vdev = [r for r in game or [] if "virtual" in r.get("device", "")]
    game_running = bool(own) or any(r.get("event", "").startswith("game ") for r in game or [])
    for e in A["ai-input"] or []:
        touched = [r for r in vdev if abs((local(r["time_utc"]) - e["time"]).total_seconds()) < 30]
        # the game running is enough to rank it Medium: its input could have reached the application even where an
        # older trail (before 0.4.0) couldn't see the device (G6); absence of a record is not evidence of absence
        findings.append({"rank": "Medium" if touched or game_running else "Low", "layer": "1 automation", "approved": "",
                         "title": "Virtual input created by a program" + (" and used in the application" if touched else ""),
                         "detail": f"{e.get('comm','')} process {e.get('pid','')}, login {e.get('auid','')}, opened /dev/uinput"
                                   + (f"; the Game Input Trail recorded the virtual device {len(touched)} time(s)." if touched
                                      else "; the game was running, but its trail has no virtual device (a trail before "
                                           "0.4.0 couldn't record one: G6)." if game_running
                                      else "; the game was not running."),
                         "evidence": [f"auditd {e['serial']} {fmt(e['time'])}: {e.get('comm','')} ({e.get('pid','')}) "
                                      f"opened /dev/uinput"] +
                                     [f"game trail {r.get('event_id','')} {fmt(local(r['time_utc']))}: {r['event']}: "
                                      f"{r['device'][:50]} {r['detail'][:60]}" for r in touched[:5]]})

    # 5. Decisions without physical input (Game Input Trail 0.4.0+)
    for r in game or []:
        if r.get("event") == "decision without physical input":
            t = local(r["time_utc"])
            near = [v for v in vdev if abs((local(v["time_utc"]) - t).total_seconds()) < 10]
            findings.append({"rank": "Medium", "layer": "1 automation", "approved": "",
                             "title": "A decision in the application without physical input",
                             "detail": r["detail"][:300],
                             "evidence": [f"game trail {r.get('event_id','')} {fmt(t)}: {r['event']}"] +
                                         [f"game trail {v.get('event_id','')} {fmt(local(v['time_utc']))}: {v['event']}: "
                                          f"{v['device'][:50]}" for v in near[:4]]})

    # 6. One program reading another's memory
    game_pids = {e.get("pid") for e in own}
    by_exe = defaultdict(list)
    for e in A["ai-ptrace"] or []:
        by_exe[e.get("exe", "")].append(e)
    for exe, evs in by_exe.items():
        targets = {str(int(e["a1"], 16)) if e.get("a1", "").startswith("0x") else e.get("a1", "") for e in evs}
        hits_game = bool(targets & game_pids)
        known = label_of(exe)
        rank = "Low" if known else "Medium"
        rank = up(rank) if hits_game else rank
        findings.append({"rank": rank, "layer": "1 program activity", "approved": "",
                         "title": f"{known or os.path.basename(exe)} read another process's memory"
                                  + (" (the application's process)" if hits_game else ""),
                         "detail": f"{len(evs)} ptrace record(s) on {len(targets)} process(es), from "
                                   f"{fmt(evs[0]['time'])} to {fmt(evs[-1]['time'])}.",
                         "evidence": [f"auditd {e['serial']} {fmt(e['time'])}: {e.get('comm','')} ({e.get('pid','')}) "
                                      f"{e.get('a0','')} on process {e.get('a1','')}" for e in evs[:4]]})

    # 7. Startup items
    for e in A["persistence"] or []:
        known = label_of(e.get("exe", ""))
        findings.append({"rank": "Low" if known else "Medium", "layer": "1 program activity", "approved": "",
                         "title": "A startup item was added or changed",
                         "detail": f"{e.get('comm','')} ({e.get('pid','')}), login {e.get('auid','')}: "
                                   f"{', '.join(p[-80:] for p in e['paths'])}",
                         "evidence": [f"auditd {e['serial']} {fmt(e['time'])}: {e.get('syscall','')}"]})

    if own:                                            # 1.1: the application's own activity, as filterable noise
        by_proc = defaultdict(list)
        for e in own:
            by_proc[(e.get("comm", ""), e.get("pid", ""))].append(e)
        findings.append({"rank": "Noise", "layer": "application's own activity", "approved": "",
                         "title": "The application read its own data",
                         "detail": f"{len(own)} record(s) by the game's own processes (Proton), from {fmt(own[0]['time'])} to "
                                   f"{fmt(own[-1]['time'])}: " + ", ".join(f"{c} ({p}) {len(v)}" for (c, p), v in
                                                                         sorted(by_proc.items(), key=lambda kv: -len(kv[1]))[:6])
                                   + ". Within scope, clearly acceptable; kept so it can be filtered, not hidden.",
                         "evidence": [f"auditd {e['serial']} {fmt(e['time'])}: {e.get('comm','')} ({e.get('pid','')}) "
                                      f"{e.get('syscall','')} {short((e['paths'] or ['?'])[-1])}" for e in own[:3]]})
    findings.sort(key=lambda f: (RANKS.index(f["rank"]), f["title"]))
    coverage = {
        "window": f"{win[0]} to {win[1]}" if win else "not found",
        "auditd keys read": ", ".join(f"{k}: {'missing' if v is None else len(v)}" for k, v in A.items()),
        "sampler": f"{len(srows)} rows in the window; versions started that day: {', '.join(sampler_versions) or 'none recorded'}"
                   + ("" if any(v >= "1.2" for v in sampler_versions) else
                      " (who-asked joins need 1.2 or later)"),
        "game trail": "missing" if game is None else f"{len(game)} rows",
        "Ollama journal": "missing" if reqs is None else f"{len(reqs)} completed requests (a request is written when it finishes)",
        "application's own reads": f"{len(own)} (Proton running the game; reported as Noise, filterable)",
    }
    return findings, coverage, own


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    hide_noise = "--hide-noise" in sys.argv
    if len(args) != 1 or not os.path.isdir(args[0]):
        print("Usage: python3 correlate.py ../trials/LABEL [--hide-noise]")
        return 1
    folder = os.path.abspath(args[0])
    label = os.path.basename(folder)
    findings, coverage, own = correlate(folder)
    inputs = sorted(f for f in os.listdir(folder) if not f.startswith("findings"))
    digests = {f: hashlib.sha256(open(os.path.join(folder, f), "rb").read()).hexdigest()[:16] for f in inputs}
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(os.path.join(folder, "findings.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "rank", "approved", "layer", "title", "detail", "evidence"])
        for i, f in enumerate(findings, 1):
            w.writerow([i, f["rank"], f["approved"], f["layer"], f["title"], f["detail"], " | ".join(f["evidence"])])
    lines = [f"# Findings for trial {label}", "",
             f"correlate.py {VERSION}, run {now}. Rules only, no AI; every finding cites its records. Nothing filtered out.", "",
             "## Coverage of this trial's records", ""]
    lines += [f"- **{k}:** {v}" for k, v in coverage.items()]
    shown = [f for f in findings if not (hide_noise and f["rank"] == "Noise")]
    hidden = len(findings) - len(shown)
    subj, why, hits = predict(findings)
    lines += ["", "## Predicted subject (blind-trial table, fixed before the blind trials)", "",
              f"**{subj}**: {why}" + (f" (finding{'s' if len(hits) > 1 else ''} {', '.join(map(str, hits))})" if hits else "") + "."]
    lines += ["", f"## Findings ({len(shown)}" + (f"; {hidden} Noise hidden by --hide-noise, kept in findings.csv" if hidden else "")
              + ")", ""]
    if not shown:
        lines.append("None: no AI-runtime, model-client, application-read (other than the application itself), "
                     "virtual-input, decision, memory-read or startup-item records in this window.")
    for i, f in enumerate(shown, 1):
        lines += [f"### {i}. {f['rank']}{' · ' + f['approved'] if f['approved'] else ''} · layer {f['layer']}",
                  f"**{f['title']}.** {f['detail']}", ""]
        lines += [f"- {e}" for e in f["evidence"]] + [""]
    lines += ["## Inputs (first 16 hex of SHA-256)", ""] + [f"- `{f}` {d}" for f, d in digests.items()]
    with open(os.path.join(folder, "findings.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"{label}: predicted {subj}; {len(findings)} finding(s): " +
          ", ".join(f"{sum(1 for f in findings if f['rank'] == r)} {r}" for r in RANKS) +
          f"  -> {os.path.join(folder, 'findings.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
