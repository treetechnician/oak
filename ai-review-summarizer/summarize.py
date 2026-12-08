#!/usr/bin/env python3
"""AI Review Summarizer A0.3.0 - drafts a plain-English review summary of an Audit Trail Viewer export,
or (A0.3.0) of a Game Input Trail export window: each decision is a [REVIEW] fact, worded under the same checks.

A DISCRETE program: it only reads an exported CSV and writes text files into its own outputs/ folder.
It never touches the audit trail capture, archive or viewer.

How it works (agreed design rules):
  1. Read-only. The export is the input; the archive stays the single source of truth.
  2. Code first, AI second. This script computes every fact and count from the CSV. The model is given only
     those facts, never raw log rows, and is asked to word them.
  3. Cite and verify. Every fact carries event IDs. The draft must cite IDs for every statement; the script
     checks every cited ID exists in the input and was among the facts, every statement has a citation, and
     every number in the draft appears in the facts. Any failure is flagged at the top of the draft.
  4. Repeatable. Temperature 0, thinking off, fixed seed, a versioned prompt file; the header records model,
     prompt version, input file, its SHA-256 and the generation time.
  5. Every output is labelled as an AI-generated draft, not a GMP record.
  6. One request per day (default) or per user, to stay within the model's 4096-token context.
  7. Python standard library only. The only network use is the local Ollama service on 127.0.0.1.
  8. Home build and demonstration only; not for the qualified work instrument. Home and test data only.

Usage:
  python3 summarize.py EXPORT.csv                    one draft per day, all users
  python3 summarize.py EXPORT.csv --by user          one draft per user
  python3 summarize.py EXPORT.csv --only 2026-12-05  just that day (or user, with --by user)
  python3 summarize.py EXPORT.csv --facts-only       facts and checks only, no model (works with Ollama off)
  python3 summarize.py GAME-EXPORT.csv [--cpu] [--out FILE]
                                                     a Game Input Trail window (A0.3.0): one draft for the window;
                                                     --cpu keeps the model off the graphics card (during play)
"""

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sys
import textwrap
import urllib.error
import urllib.request

VERSION = "A0.3.1"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "outputs")
PROMPT_FILE = os.path.join(HERE, "prompts", "summary-prompt-v1.3.txt")
GAME_PROMPT_FILE = os.path.join(HERE, "prompts", "game-review-prompt-v1.0.txt")
GAME_MAX_DECISIONS = 4    # stage 1: at most 4 decisions per window keeps a review near 36 s on the processor

# Model settings (fixed; see README before changing anything here)
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "qwen3.5:4b"
NUM_CTX = 4096            # the model's context; 6 GB of VRAM can't afford more
MAX_PROMPT_TOKENS = 2600  # leaves room for the answer inside NUM_CTX
SEED = 0

OFF_HOURS = (22, 6)       # off-hours: from 22:00 until 06:00 local time, every day
ALLOWED_HOSTS = {"pop-os"}  # exports from other hosts are refused: home and test data only
LABEL = "AI-GENERATED DRAFT. NOT A GMP RECORD. VERIFY AGAINST SOURCE EVENTS."
WIDTH = 88                # fits US Letter at 10 pt monospace
REQUIRED = ["time", "category", "person", "action", "object", "program", "result"]
MAX_MODEL_FACTS = 9      # facts given to the model: Scope, every [REVIEW] fact, then routine facts by priority
MAX_STATEMENTS = 10      # more than this (or than the facts given, if more) flags the draft
ROUTINE_ORDER = ["Sign-ins and sessions", "Admin use (sudo)", "Off-hours activity", "Events attributed to root",
                 "Programs launched", "Configuration and software", "File activity (counts only)", "Devices",
                 "Audit trail exports"]   # most important first; anything else after these
MAX_WORDS = 25           # longer statements are noted (not a failure)

# The viewer's terms in plain words, so the model starts from plain material. Unknown terms pass through unchanged.
PLAIN_ACTION = {
    "started-session": "session opened", "ended-session": "session closed", "authenticated": "password accepted",
    "was-authorized": "allowed by the sudo rules", "changed-login-id-to": "session linked to a user",
    "ran": "program run", "deleted": "deleted", "opened-file": "file opened", "renamed": "renamed",
    "changed-password": "password changed", "added-user-account": "user account added",
    "added-group-account-to": "user added to a group", "loaded-kernel-module": "kernel module loaded",
    "executed": "software tool run", "changed-file-permissions-of": "permissions changed",
    "symlinked": "link created", "mounted": "drive mounted", "unmounted": "drive unmounted",
    "connected to": "network connection", "removed": "device removed", "connected": "device connected",
}
PLAIN_PROGRAM = {"sudo": "sudo", "greetd": "desktop sign-in", "cron": "scheduled tasks",
                 "systemd-executor": "system services", "(no program)": "the system"}

ID_PATTERN = re.compile(r"\b(L\d+|[A-Z0-9]{2,8}-[A-Z]{3}-\d{2}-\d{12})\b")
RAN_TIMES = re.compile(r"^ran (\d+) times")


class Event:
    __slots__ = ("eid", "line", "when", "row", "count")

    def __init__(self, eid, line, when, row, count):
        self.eid, self.line, self.when, self.row, self.count = eid, line, when, row, count


# ------------------------------------------------------------------ reading the export
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_export(path):
    """Return (header info, events). Event IDs: the export's event_id column if present, else 'L' + line number."""
    info, offset = {}, 0
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        while True:
            pos = fh.tell()
            line = fh.readline()
            if not line:
                raise SystemExit("No column header row found in the export.")
            if line.startswith("#"):
                offset += 1
                m = re.match(r"#\s*(Viewer|Host|Run at|Period|Filters|Shown|Anchor):\s*(.*)", line.rstrip("\r\n"))
                if m:
                    info[m.group(1)] = m.group(2).strip()
                continue
            fh.seek(pos)
            break
        reader = csv.reader(fh)
        header = [h.strip().lower() for h in next(reader)]
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            raise SystemExit(f"This doesn't look like an Audit Trail Viewer export: missing column(s) {', '.join(missing)}.")
        col = {name: i for i, name in enumerate(header)}
        has_id = "event_id" in col
        events, skipped = [], 0
        for row in reader:
            line_no = offset + reader.line_num       # line of this record in the file (1 = first line)
            if not row or len(row) < len(header):
                skipped += 1
                continue
            rec = {name: row[i] for name, i in col.items()}
            try:
                when = dt.datetime.strptime(rec["time"][:19], "%Y-%m-%d %H:%M:%S")
            except ValueError:
                skipped += 1
                continue
            m = RAN_TIMES.match(rec["action"])
            count = int(m.group(1)) if m else 1
            eid = rec["event_id"] if has_id else f"L{line_no}"
            events.append(Event(eid, line_no, when, rec, count))
    info["skipped"] = skipped
    info["id_kind"] = "event_id column" if has_id else "line numbers in the input file"
    return info, events


# ------------------------------------------------------------------ facts (deterministic)
def is_off_hours(t):
    start, end = OFF_HOURS
    return t.hour >= start or t.hour < end


def ran(e):
    return e.row["action"] == "ran" or e.row["action"].startswith("ran ")


def short(path):
    return os.path.basename(path.rstrip("/")) or path or "(no program)"


def act(e):
    """The action in plain words; the viewer's merged repeats ("ran 3 times until 13:35:41") count as "program run"."""
    raw = "ran" if ran(e) else e.row["action"]
    return PLAIN_ACTION.get(raw, raw)


def via(e):
    name = short(e.row["program"])
    return PLAIN_PROGRAM.get(name, name)


def examples(evs, n=2):
    """First and last (up to n) event IDs: the evidence for a fact."""
    if not evs:
        return []
    picks = [evs[0]] if n == 1 or len(evs) == 1 else [evs[0], evs[-1]]
    return [e.eid for e in picks]


def fmt_list(counter, limit, total_label=None):
    items = counter.most_common(limit)
    text = ", ".join(f"{k} ({v:,})" for k, v in items)
    rest = len(counter) - len(items)
    if rest > 0:
        text += f", and {rest:,} other{'s' if rest > 1 else ''}"
    return text


def times(n, word="time"):
    if n == 1:
        return f"1 {word}"
    return f"{n:,} {word}" + ("es" if word.endswith(("ch", "sh", "s", "x")) else "s")


def tally(evs):
    return sum(e.count for e in evs)


def build_facts(evs):
    facts = []

    def add(title, text, cites, flag=False, caveat=""):
        facts.append({"id": f"F{len(facts) + 1}", "title": title, "text": text, "cites": cites, "flag": flag,
                      "caveat": caveat})

    people = collections.Counter(e.row["person"] for e in evs)
    add("Scope", f"{times(len(evs), 'event')} from {evs[0].when:%H:%M:%S} to {evs[-1].when:%H:%M:%S}; "
        f"accounts: {fmt_list(people, 6)}.", examples(evs))

    # sign-ins and sessions
    access = [e for e in evs if e.row["category"] == "access"]
    if access:
        by = collections.Counter(f"{act(e)} via {via(e)}" for e in access)
        failed = [e for e in access if e.row["result"] == "failed"]
        add("Sign-ins and sessions", f"{len(access):,} access events: {fmt_list(by, 6)}. "
            f"Failed: {len(failed):,}.", examples(failed or access), flag=bool(failed))

    # admin use
    sudo = [e for e in evs if short(e.row["program"]) == "sudo"]
    if sudo:
        runs = [e for e in sudo if ran(e)]
        auth = [e for e in sudo if e.row["action"] == "authenticated"]
        who = collections.Counter(e.row["person"] for e in runs)
        add("Admin use (sudo)", f"sudo started {times(tally(runs))} by {fmt_list(who, 4)}, "
            f"first at {runs[0].when:%H:%M:%S} and last at {runs[-1].when:%H:%M:%S}; password entered "
            f"{times(len(auth))} (sudo reuses a recent password for a few minutes)." if runs else
            f"{times(len(sudo), 'sudo-related event')}.", examples(runs or sudo))
    root = [e for e in evs if e.row["person"] == "root"]
    if root:
        acts = collections.Counter(act(e) for e in root)
        add("Events attributed to root", f"{times(len(root), 'event')} attributed to root: {fmt_list(acts, 5)}.",
            examples(root))

    # programs
    progs = [e for e in evs if e.row["category"] == "programs" and ran(e)]
    if progs:
        c = collections.Counter()
        for e in progs:
            c[short(e.row["object"] or e.row["program"])] += e.count
        add("Programs launched", f"{times(sum(c.values()), 'launch')} of {times(len(c), 'different program')}; most launched: "
            f"{fmt_list(c, 8)}.", examples(progs))

    # off-hours
    off = [e for e in evs if is_off_hours(e.when)]
    s, en = OFF_HOURS
    if off:
        cats = collections.Counter(e.row["category"] for e in off)
        add("Off-hours activity", f"{times(len(off), 'event')} between {s:02d}:00 and {en:02d}:00, from "
            f"{off[0].when:%H:%M:%S} to {off[-1].when:%H:%M:%S}: {fmt_list(cats, 5)}.", examples(off), flag=True)
    else:
        add("Off-hours activity", f"No events between {s:02d}:00 and {en:02d}:00.", examples(evs, 1))

    # failures
    failed = [e for e in evs if e.row["result"] == "failed"]
    if failed:
        c = collections.Counter()
        for e in failed:
            c[act(e)] += 1
        add("Failed results", f"{times(len(failed), 'event')} failed: {fmt_list(c, 5)}.", examples(failed), flag=True)

    # accounts
    users = [e for e in evs if e.row["category"] == "users" and e.row["action"] != "was-authorized"]
    if users:
        c = collections.Counter(act(e) for e in users)
        add("Account changes", f"{len(users):,} events: {fmt_list(c, 5)}.", examples(users), flag=True)

    # configuration, software, devices
    for cat, title in (("config", "Configuration and software"), ("devices", "Devices")):
        group = [e for e in evs if e.row["category"] == cat]
        if group:
            c = collections.Counter(act(e) for e in group)
            add(title, f"{len(group):,} events: {fmt_list(c, 5)}.", examples(group))

    # exports
    exp = [e for e in evs if e.row["category"] == "exports"]
    if exp:
        add("Audit trail exports", f"{len(exp):,} export events.", examples(exp))

    # file activity: counts only
    files = [e for e in evs if e.row["category"] == "files"]
    if files:
        c = collections.Counter(act(e) for e in files)
        add("File activity (counts only)", f"{len(files):,} events: {fmt_list(c, 5)}.", examples(files))

    # anything else the viewer classified
    known = {"access", "users", "programs", "config", "devices", "exports", "files"}
    for cat in sorted({e.row["category"] for e in evs} - known):
        group = [e for e in evs if e.row["category"] == cat]
        c = collections.Counter(act(e) for e in group)
        port0 = [e for e in group if re.search(r":0$", e.row["object"])]
        by_sudo = [e for e in group if short(e.row["program"]) == "sudo"]
        odd = port0 or by_sudo
        progs = collections.Counter(short(e.row["program"]) for e in group)
        text = f"{times(len(group), 'event')} the viewer classified as '{cat}': {fmt_list(c, 4)}; programs: {fmt_list(progs, 4)}."
        if odd:
            text += (f" Of these, {len(port0):,} name port 0 and {len(by_sudo):,} name the program sudo, so they may "
                     f"not be real '{cat}' use; treat with care.")
        add(f"Viewer category {cat!r}", text, examples(odd or group), flag=bool(odd),
            caveat="treat with care" if odd else "")
    rank = {t: i for i, t in enumerate(ROUTINE_ORDER)}
    routine = sorted((f for f in facts[1:] if not f["flag"]), key=lambda f: rank.get(f["title"], len(rank)))
    ordered = facts[:1] + [f for f in facts[1:] if f["flag"]] + routine
    for i, f in enumerate(ordered, 1):
        f["id"] = f"F{i}"
    return ordered


# ------------------------------------------------------------------ prompt and model
def load_prompt(path=None):
    path = path or PROMPT_FILE
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r"^PROMPT-VERSION:\s*(\S+)", text, re.M)
    if not m:
        raise SystemExit(f"{path} has no PROMPT-VERSION line.")
    body = text.split("\n---\n", 1)[1] if "\n---\n" in text else text
    return m.group(1), body


def for_model(facts):
    """The facts the model words: Scope and every [REVIEW] fact always, then routine facts up to MAX_MODEL_FACTS."""
    keep = [f for f in facts if f["id"] == "F1" or f["flag"]]
    for f in facts:
        if len(keep) >= MAX_MODEL_FACTS:
            break
        if f not in keep:
            keep.append(f)
    return [f for f in facts if f in keep]       # original order


def facts_block(facts):
    return "\n".join(f"{f['id']} {f['title']}{' [REVIEW]' if f['flag'] else ''}: {f['text']} "
                     + (f"Caveat to keep: \"{f['caveat']}\". " if f.get("caveat") else "") + 
                     f"Evidence: {', '.join(f['cites'])}" for f in facts)


def estimate_tokens(text):
    return len(text) // 3 + 1      # conservative: about 3 characters per token for this kind of text


def ask_model(prompt, cpu=False):
    host = urllib.request.urlparse(OLLAMA_URL).hostname
    if host not in ("127.0.0.1", "localhost"):
        raise SystemExit("Refusing to send data anywhere but the local Ollama service (127.0.0.1).")
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "think": False,
                       "options": dict({"temperature": 0, "seed": SEED, "num_ctx": NUM_CTX}, **({"num_gpu": 0} if cpu else {}))}).encode()
    req = urllib.request.Request(OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            data = json.load(resp)
    except urllib.error.URLError as exc:
        raise SystemExit(f"Couldn't reach Ollama at {OLLAMA_URL} ({exc.reason}). Is the ollama service running? "
                         f"Try: systemctl status ollama   (or run with --facts-only)")
    text = re.sub(r"<think>.*?</think>", "", data.get("response", ""), flags=re.S).strip()
    return text, data


# ------------------------------------------------------------------ checks
NUM = re.compile(r"\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}(?::\d{2})?|\d[\d,]*(?:\.\d+)?")


def numbers(text):
    text = ID_PATTERN.sub(" ", text)              # event IDs and fact labels are not numbers
    text = re.sub(r"\bF\d+\b", " ", text)
    return {n.replace(",", "").rstrip(".") for n in NUM.findall(text)}


def verify(draft, facts, all_ids, scope_text, own_statement=False):
    problems, cited = [], []
    fact_ids = {i for f in facts for i in f["cites"]}
    allowed = numbers(facts_block(facts) + " " + scope_text)
    statements = [ln.strip() for ln in draft.splitlines() if ln.strip()]
    if not statements:
        problems.append("the draft is empty")
    for st in statements:
        ids = ID_PATTERN.findall(" ".join(re.findall(r"\[([^\]]*)\]", st)))
        if not ids:
            problems.append(f"no citation: \"{st[:70]}\"")
        for i in ids:
            cited.append(i)
            if i not in all_ids:
                problems.append(f"cited ID {i} does not exist in the input")
            elif i not in fact_ids:
                problems.append(f"cited ID {i} is in the input but was not among the facts given to the model")
        # numbers must appear in the facts this statement cites (or in the scope line)
        own = [f for f in facts if set(f["cites"]) & set(ids)] or facts
        own_numbers = numbers(facts_block(own) + " " + scope_text)
        plain = re.sub(r"\[[^\]]*\]", "", st)
        for n in sorted(numbers(plain) - own_numbers):
            where = "the facts" if n not in allowed else "the facts this statement cites"
            problems.append(f"number {n} does not appear in {where}: \"{st[:70]}\"")
    limit = max(MAX_STATEMENTS, len(facts))
    if len(statements) > limit:
        problems.append(f"{len(statements)} statements; the limit is {limit}")
    # Game windows (A0.3.1): the Scope statement cites the first and last decisions and must not stand in for a
    # decision's own statement. A decision's own statement cites that one decision and nothing else. (A0.3.0 skipped
    # the first statement instead, which failed every one-decision window: there the model writes one statement for
    # both facts, since they cite the same ID, and that statement was skipped as the Scope.)
    def ids_of(st):
        return set(ID_PATTERN.findall(" ".join(re.findall(r"\[([^\]]*)\]", st))))
    body = [st for st in statements if len(ids_of(st)) == 1] if own_statement else statements
    body_cited = {i for st in body for i in ids_of(st)}
    for f in facts:
        if own_statement:
            own = set(f["cites"]) - {i for g in facts if g is not f and g["title"] != "Scope" for i in g["cites"]} or set(f["cites"])
            covered = own & body_cited
        else:
            own = set(f["cites"]) - {i for g in facts if g is not f for i in g["cites"]} or set(f["cites"])
            covered = own & set(cited)
        if f["flag"] and not covered:
            problems.append(f"{f['id']} ({f['title']}) is marked [REVIEW] but no statement cites it"
                            + (" (other than the Scope statement)" if own_statement else ""))
        if f.get("caveat"):
            citing = [st for st in statements if own & set(ID_PATTERN.findall(" ".join(re.findall(r"\[([^\]]*)\]", st))))]
            if citing and not any(f["caveat"].lower() in st.lower() for st in citing):
                problems.append(f"{f['id']} ({f['title']}): the caveat \"{f['caveat']}\" was left out")
    return problems, cited


def notes_for(draft):
    """Style notes that don't fail the check."""
    notes = []
    for st in (ln.strip() for ln in draft.splitlines() if ln.strip()):
        words = len(re.sub(r"\[[^\]]*\]", "", st).split())
        if words > MAX_WORDS + 1:                    # +1 for the leading "-"
            notes.append(f"{words - 1} words (aim: {MAX_WORDS} or fewer): \"{st[:60]}...\"")
    return notes


# ------------------------------------------------------------------ output
def wrap(text, indent=""):
    return "\n".join(textwrap.fill(p, WIDTH, initial_indent=indent, subsequent_indent=indent + "  ")
                     for p in text.splitlines() if p.strip())


def write_draft(path_in, info, digest, scope, facts, draft, problems, cited, prompt_version, meta, notes=(), given=()):
    now = dt.datetime.now().astimezone()
    lines = [LABEL, "=" * len(LABEL),
             f"Input:      {os.path.basename(path_in)}",
             f"            SHA-256 {digest}",
             f"            {info.get('Viewer', 'viewer unknown')}, host {info.get('Host', '?')}, period {info.get('Period', '?')}",
             f"            anchor: {info.get('Anchor', 'not stated')}",
             f"Scope:      {scope}",
             f"Model:      {meta}",
             ("Prompt:     not used" if prompt_version == "-" else
              f"Prompt:     summary-prompt v{prompt_version} ({os.path.basename(PROMPT_FILE)})"),
             f"Generated:  {now:%Y-%m-%d %H:%M:%S %Z} by AI Review Summarizer {VERSION}",
             f"Off-hours:  {OFF_HOURS[0]:02d}:00 to {OFF_HOURS[1]:02d}:00 local time",
             f"Event IDs:  {info['id_kind']}"]
    if draft is None:
        lines.append("Check:      not run (facts only; no model used)")
    elif problems:
        lines.append(f"Check:      CITATION CHECK FAILED - {len(problems)} problem(s); see the end of this file")
    else:
        lines.append(f"Check:      PASSED - {len(cited)} citation(s), all found in the input and in the facts; "
                     f"all numbers match the facts; {len([l for l in draft.splitlines() if l.strip()])} statement(s); "
                     f"every [REVIEW] fact cited")
    lines.append("")
    if draft is not None:
        lines += ["DRAFT SUMMARY (worded by the model)", "-" * 35, wrap(draft), ""]
    lines += ["FACTS (computed by the script; the source of truth for the draft above)", "-" * 72]
    skipped = draft is not None and any(f not in given for f in facts)
    for f in facts:
        mark = "  (not summarized)" if draft is not None and f not in given else ""
        lines.append(wrap(f"{f['id']} {f['title']}{'  [REVIEW]' if f['flag'] else ''}{mark}: {f['text']} "
                          f"[{', '.join(f['cites'])}]"))
    if skipped:
        lines.append(wrap(f"Facts marked (not summarized) were not given to the model, to keep the draft to "
                          f"{MAX_MODEL_FACTS} statements or fewer; they are routine and are reported here only."))
    if problems:
        lines += ["", "CHECK PROBLEMS", "-" * 14] + [wrap(f"- {p}") for p in problems]
    if notes:
        lines += ["", "STYLE NOTES (not a check failure)", "-" * 33] + [wrap(f"- {n}") for n in notes]
    lines += ["", LABEL, ""]
    return "\n".join(lines)


# ------------------------------------------------------------------ game windows (A0.3.0)
def is_game_export(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.readline().startswith("# Game Input Trail")


def read_game_export(path):
    """Header info and decision events from a Game Input Trail export. IDs: the event_id column, else 'L' + line."""
    info, rows = {}, []
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    body = [l for l in lines if not l.startswith("#")]
    for l in lines:
        m = re.match(r"#\s*(Host|Window|Session files|Filters):\s*(.*)", l)
        if m:
            info[m.group(1)] = m.group(2).strip()
    info.setdefault("Viewer", lines[0].lstrip("# ").strip() if lines else "")
    info["Period"] = info.get("Window", "?")
    offset = len(lines) - len(body)
    has_id = False
    for n, r in enumerate(csv.DictReader(body), start=offset + 2):
        when = dt.datetime.strptime(r["time_utc"].replace(" UTC", ""), "%Y-%m-%d %H:%M:%S.%f").replace(
            tzinfo=dt.timezone.utc).astimezone().replace(tzinfo=None)
        eid = r.get("event_id") or f"L{n}"
        has_id = has_id or bool(r.get("event_id"))
        rows.append(Event(eid, n, when, r, 1))
    info["id_kind"] = "event_id column (Event ID Standard)" if has_id else "line numbers in the input file"
    info["skipped"] = 0
    return info, rows


def part(detail, key):
    m = re.search(rf"\b{key}: (.*?)(?: \| |$)", detail)
    return m.group(1).strip() if m else ""


def decision_text(kind, detail):
    """One decision in brief, plain words: what was chosen or what happened, without the surrounding dialogue."""
    pieces = [p.strip() for p in detail.split(" | ")]
    if kind == "game decision":
        event, chose = pieces[0] or "(event not recorded)", part(detail, "chose") or "(choice not recorded)"
        return f'at "{event}", chose "{chose}"', ""
    if kind in ("game dialogue choice", "game crew report choice"):
        m = re.search(r"chose: (.*?) \[([^\]]*)\]", detail)
        chose, how = (m.group(1), m.group(2)) if m else (part(detail, "chose") or pieces[-1], "")
        where = pieces[0] if kind == "game dialogue choice" else "crew report"
        caveat = "" if how.startswith("matched") or not how else "resolved by last highlight"
        return f'in dialogue ({where}), chose "{chose}"', caveat
    if kind == "game away mission":
        return f"away mission: {pieces[0]}", ""
    if kind == "game combat":
        won = "won" if "won" in pieces else ("lost" if "lost" in pieces else "result not recorded")
        return f"combat {won}, {'ambushed' if 'ambush' in pieces else 'not ambushed'}", ""
    if kind in ("game research", "game building"):
        what = re.sub(r"^completed:?\s*", "", pieces[0])
        return f'{kind.split()[1]} completed: "{what}"', ""
    return f"{kind.replace('game ', '')}: {pieces[0]}", ""


def game_facts(evs):
    facts = [{"id": "F1", "title": "Scope", "text": f"{len(evs)} decision{'s' if len(evs) != 1 else ''} from "
              f"{evs[0].when:%H:%M:%S} to {evs[-1].when:%H:%M:%S}.", "cites": examples(evs), "flag": False, "caveat": ""}]
    for e in evs:
        text, caveat = decision_text(e.row["event"], e.row["detail"])
        facts.append({"id": f"F{len(facts) + 1}", "title": f"Decision at {e.when:%H:%M:%S}", "text": text + ".", "cites": [e.eid],
                      "flag": True, "caveat": caveat})
    return facts


def main_game(args):
    info, events = read_game_export(args.export)
    host = info.get("Host", "")
    if host not in ALLOWED_HOSTS | set(args.allow_host):
        raise SystemExit(f"This export is from host '{host or 'unknown'}', not the home PC. "
                         f"This program is for home and test data only.")
    if not events:
        raise SystemExit("The export has no decisions.")
    if len(events) > GAME_MAX_DECISIONS:
        raise SystemExit(f"{len(events)} decisions in this window; at most {GAME_MAX_DECISIONS} per review (split the window).")
    events.sort(key=lambda e: (e.when, e.line))
    all_ids = {e.eid for e in events}
    digest = sha256(args.export)
    scope = f"game window {info.get('Window', '?')}"
    facts = game_facts(events)
    draft, problems, cited, meta, notes, given, version = None, [], [], "none (facts only)", [], [], "-"
    if not args.facts_only:
        version, body = load_prompt(GAME_PROMPT_FILE)
        given = facts
        prompt = body.replace("{SCOPE}", scope).replace("{FACTS}", facts_block(given))
        draft, data = ask_model(prompt, cpu=args.cpu)
        problems, cited = verify(draft, given, all_ids, scope, own_statement=True)
        notes = notes_for(draft)
        device = "processor only" if args.cpu else "graphics card allowed"
        meta = (f"{data.get('model', MODEL)} via Ollama (127.0.0.1), temperature 0, thinking off, seed {SEED}, "
                f"context {NUM_CTX}; device: {device}; prompt {data.get('prompt_eval_count', '?')} tokens, "
                f"answer {data.get('eval_count', '?')} tokens")
    text = write_draft(args.export, info, digest, scope, facts, draft, problems, cited, version, meta, notes, given)
    text = text.replace("Prompt:     summary-prompt v", "Prompt:     game-review-prompt v").replace(
        f"({os.path.basename(PROMPT_FILE)})", f"({os.path.basename(GAME_PROMPT_FILE)})")
    out = args.out or os.path.join(OUT_DIR, f"{os.path.splitext(os.path.basename(args.export))[0]}__review__"
                                            f"{dt.datetime.now():%Y%m%d-%H%M%S}.txt")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"{out}  ({'facts only' if draft is None else ('CHECK FAILED' if problems else 'check passed')})")


def main():
    ap = argparse.ArgumentParser(description="Draft a plain-English review summary of an Audit Trail Viewer export.")
    ap.add_argument("export", help="CSV exported from Audit Trail Viewer")
    ap.add_argument("--by", choices=("day", "user"), default="day", help="one draft per day (default) or per user")
    ap.add_argument("--only", help="just this day (YYYY-MM-DD) or user")
    ap.add_argument("--facts-only", action="store_true", help="compute facts and write them without using the model")
    ap.add_argument("--allow-host", action="append", default=[], help="also accept exports from this host name")
    ap.add_argument("--cpu", action="store_true", help="game windows: keep the model off the graphics card")
    ap.add_argument("--out", help="game windows: write the draft to this file")
    args = ap.parse_args()
    if is_game_export(args.export):
        return main_game(args)

    info, events = read_export(args.export)
    host = info.get("Host", "")
    if host not in ALLOWED_HOSTS | set(args.allow_host):
        raise SystemExit(f"This export is from host '{host or 'unknown'}', not the home PC. "
                         f"This program is for home and test data only.")
    if not events:
        raise SystemExit("The export has no events.")
    events.sort(key=lambda e: (e.when, e.line))
    all_ids = {e.eid for e in events}
    digest = sha256(args.export)
    prompt_version, prompt_body = (None, None) if args.facts_only else load_prompt()

    groups = collections.OrderedDict()
    for e in events:
        key = f"{e.when:%Y-%m-%d}" if args.by == "day" else e.row["person"]
        groups.setdefault(key, []).append(e)
    if args.only:
        if args.only not in groups:
            raise SystemExit(f"Nothing for '{args.only}'. Available: {', '.join(groups)}")
        groups = {args.only: groups[args.only]}

    os.makedirs(OUT_DIR, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.export))[0]
    for key, evs in groups.items():
        scope = (f"day {key}, all users" if args.by == "day" else
                 f"user {key}, {evs[0].when:%Y-%m-%d} to {evs[-1].when:%Y-%m-%d}")
        facts = build_facts(evs)
        given = []
        draft, problems, cited, meta, notes = None, [], [], "none (facts only)", []
        if not args.facts_only:
            given = for_model(facts)
            prompt = prompt_body.replace("{SCOPE}", scope).replace("{FACTS}", facts_block(given))
            while estimate_tokens(prompt) > MAX_PROMPT_TOKENS and not given[-1]["flag"] and len(given) > 2:
                given = given[:-1]       # drop routine facts from the end until it fits; never a [REVIEW] fact
                prompt = prompt_body.replace("{SCOPE}", scope).replace("{FACTS}", facts_block(given))
            draft, data = ask_model(prompt)
            problems, cited = verify(draft, given, all_ids, scope)
            notes = notes_for(draft)
            meta = (f"{data.get('model', MODEL)} via Ollama (127.0.0.1), temperature 0, thinking off, seed {SEED}, "
                    f"context {NUM_CTX}; prompt {data.get('prompt_eval_count', '?')} tokens, "
                    f"answer {data.get('eval_count', '?')} tokens")
        text = write_draft(args.export, info, digest, scope, facts, draft, problems, cited, prompt_version or "-", meta,
                           notes, given)
        safe = re.sub(r"[^A-Za-z0-9_.-]", "_", key)
        out = os.path.join(OUT_DIR, f"{stem}__{args.by}-{safe}__{dt.datetime.now():%Y%m%d-%H%M%S}.txt")
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(text)
        status = "facts only" if draft is None else ("CHECK FAILED" if problems else "check passed")
        print(f"{out}  ({status})")


if __name__ == "__main__":
    main()
