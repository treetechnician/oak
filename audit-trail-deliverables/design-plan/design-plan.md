# Instrument Audit Trail System — Design Plan

Nov 30, 2026

## Purpose and scope

The lab system runs the built-in Linux audit daemon (auditd) and one daily job. Together they quietly record who does what on the qualified CentOS instrument, keep a daily archive with a manifest, and show records to order on screen at the lab system. Everything is installed on the lab system and qualified in place. Nothing needs routine maintenance, and the on-screen reports are only inputs that the reviewer uses to build the GMP Audit Trail Reports in the central qualified system.

**Design rules**

- Observe and record only. The system does not check or control the instrument software's own data transfers.
- Two parts only: auditd and one daily job.
- No exported report files, redundant local folders or outboxes. Reports are shown on screen; only the daily manifest anchors go to the share.
- Must not interfere with instrument operation.

Regulatory anchor: 21 CFR 11.10(e) requires that audit trail documentation be kept at least as long as the records it covers and be available for agency review and copying.

## Architecture

```
 LAB SYSTEM (qualified in place)                              NETWORK SHARE
 ┌──────────────────────────────────────────────────┐        ┌──────────────────────┐
 │  audit rules ──► auditd ──► audit log folder      │        │  dated manifest      │
 │                               (archive, keep_logs)│        │  anchors             │
 │                                     │             │        │  (create-only)       │
 │  daily job (00:05 UTC + every boot) ┤             │        │                      │
 │     1. archive closed log           │             │        │                      │
 │     2. add manifest line            │             │        │                      │
 │     3. write anchor ────────────────┼─────────────┼──────► │                      │
 │                                     ▼             │        └──────────────────────┘
 │  read-only viewer ──► records to order on screen  │
 └──────────────────────────────────────────────────┘
```

## What is captured

One auditd rules file covers everything. Each event records who did it (`auid`, the logged-in user), when, through which session and program, and what it touched.

| Activity | What auditd records |
| --- | --- |
| System access | Logins (console, remote desktop, SSH), session start and end, access path, and the programs activated during each session |
| Data files | Deletes, renames and overwrites in the data directory |
| Exports | Who ran the export, when, and to which destination. Observation only, with no check of the transfer itself. |
| User administration | useradd, usermod, passwd and changes to passwd, shadow, group and sudoers |
| Configuration | Changes to key /etc files, the vendor's config folder, kernel modules and the audit settings themselves |
| Time | Clock and time-zone changes and time-source settings; chronyd's routine corrections are filtered out |

To avoid interfering with instrument runs, the rules never watch file reads in the data directory. The kernel audit queue is also sized generously (boot with `audit=1 audit_backlog_limit=8192`).

## Daily archive, manifest and anchors

One scheduled job runs just after midnight UTC, and also at every startup, so a day missed while the computer was off is picked up at the next boot. Each run does three things.

1. **Archive.** It tells auditd to start a new log file and keeps the closed one, named by date, in the audit log folder. auditd is set to `keep_logs`, so it never deletes old files. This folder is the archive: there is no second local copy.
2. **Manifest.** It adds one line to the manifest: date, file name, size, event count, and first and last event time. Lines are only ever added, never edited.
3. **Anchor.** It writes a dated copy of the manifest to the network share. The share account can create files but not edit or delete them, so these anchors act as an outside witness. A manifest rewritten on the lab system no longer matches the anchors already on the share.

**If the computer is off at midnight**

- The job uses a systemd timer with `Persistent=true`, so a missed run happens as soon as the computer starts.
- Each run archives every closed log file that isn't in the manifest yet, so nothing is skipped no matter how many days were missed.
- If one log file spans several days because the computer was off, its manifest line shows the real first and last event times. Days with no line simply had no activity recorded, and the reason (for example, the system was off) shows in the boot and shutdown events.
- The anchor written at catch-up is a copy of the complete manifest, so the share's record is whole again after the next run.

Example manifest line:

```
2026-12-01 | audit_2026-12-01.log | 52,907,446 bytes | 67,110 events | 00:00:00 to 23:59:59 UTC
```

The raw daily log files are the original record. Reports are views built from them.

At the end of the retention period, deleting expired files is a documented, approved action under the site's records procedure. It is never automatic.

## Records to order

Records to order are shown on screen at the lab system, on demand, and never exported as files. The reviewer logs in at the instrument or by remote desktop, runs the report viewer, and reads the results while building the GMP Audit Trail Reports in the central qualified system. Nothing is added to the network, and no report files pile up anywhere.

- **Filters:** time range, person, session or access path, application, file or folder, and event category.
- **Speed:** results come straight from the daily log files and today's live log, so they are current up to the moment the report is run.
- **Read-only:** the viewer can't change or delete anything in the archive.

Each report lists events as plain sentences, with exceptions first. Its header shows the filters used, when it was run, and the manifest lines of the log files it came from. If the reviewer needs a copy for the central system, they print it or save it as a PDF from the viewer (US Letter, black and white).

| ALCOA+ attribute | How each event meets it |
| --- | --- |
| Attributable | Logged-in user, session and access path on every event |
| Legible | Plain-language sentence beside the coded fields |
| Contemporaneous | Recorded by the kernel when the action happens |
| Original | Traced to its daily log file through the manifest |
| Accurate | Manifest size and event count, checked against the anchors |
| Complete | Every closed log file is kept; nothing is filtered or deleted after capture |
| Consistent | One format for all events; times in UTC with local time shown |
| Enduring | Daily log files kept for the retention period |
| Available | On-screen reports for any retained period |

## Settings that prevent audit data loss

The previous attempt failed on retention. Each of these defaults is changed once at installation, so no ongoing maintenance is needed.

| Default behavior | Setting in this design |
| --- | --- |
| auditd keeps five 8 MB files (40 MB) and deletes the oldest | `max_log_file_action = keep_logs` |
| When the disk is low, auditd suspends logging while the instrument keeps running | `space_left_action` set to warn early; the critical-level action decided with QA |
| The kernel holds only 64 events before auditd starts at boot | Boot with `audit=1 audit_backlog_limit=8192` |
| Login history in /var/log/secure and btmp ages out in weeks | Rely only on auditd events |
| Raw logs hold numeric user IDs, which can be reused | Never reuse user IDs |

The audit log folder should be on its own filesystem, sized for the full retention period, so instrument data can never fill it.

## Validation and open questions

**Challenge tests**

- [ ] Delete, overwrite and export a test file through the vendor software; the report names the right person
- [ ] Full-size instrument run; no slowdown and no dropped audit events
- [ ] Log in by each access path; each appears with its path and the programs launched
- [ ] Create, change and disable a user; all three appear
- [ ] Change the clock and the time source; both appear
- [ ] Edit the local manifest on a test copy; it no longer matches the anchors
- [ ] Run an on-screen report for an old period

**Safety notes**

- Don't set disk-full actions to `halt` on the live instrument without a QA risk assessment. A halt mid-run can cost samples.
- Run the first full-size test on a non-GMP run.

**Open questions**

- Which CentOS version does the instrument run (`cat /etc/os-release`)?
- How large must the audit log filesystem be for the full retention period?
- Does the vendor software act under the operator's own account? Test: delete a file through it and check `auid`.
