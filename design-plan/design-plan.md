# Instrument Audit Trail System — Design Plan

*Updated December 2026 to match the working prototype (version 0.9.2).*

## Purpose and scope

The lab instrument runs Linux, and its vendor provides no audit trail functions. This design adds one without touching the vendor software.

The lab system runs Linux’s built-in audit system (auditd) and one daily job. Together they quietly record who does what on the qualified instrument, keep a daily archive with a manifest, and show records to order on screen. Everything is installed on the lab system and qualified in place. The records to order are inputs: the reviewer uses them to write the GMP Audit Trail Report in the central qualified system.

**Design rules**

- **Observe and record only.** The system does not check or control the instrument software’s own data transfers.
- **The whole qualified system.** Any program a person runs on the instrument computer is in scope, not only the GMP application.
- **Two parts only:** auditd and one daily job, plus a read-only viewer.
- **Nothing extra on the network.** Only the daily manifest anchors go to the share.
- **Must not interfere with instrument operation.**

Regulatory anchor: 21 CFR 11.10(e) requires that audit trail documentation be kept at least as long as the records it covers and be available for agency review and copying.

## Architecture

![Architecture: audit rules feed auditd, which writes to the audit log folder (the archive). One daily job archives each closed log, adds a manifest line and writes a dated anchor to the network share. A read-only viewer shows records to order on screen; unscheduled exports are labeled non-GMP. The reviewer writes the GMP Audit Trail Report in the central qualified system.](architecture.png)

## What is recorded: modern access attempt review

Counting failed logins says little about what happened once someone was in. This design records who got in, by which route, and what they did, across the whole system. Each event names the logged-in person (`auid`), the time, the session and the program.

| Category | What is recorded |
| --- | --- |
| Access | Logins, logouts and failed logins, by console, remote desktop or SSH |
| Programs | Every program started in each session, anywhere on the system; the GMP application is one of many |
| Data files | Deletes, renames and overwrites, anywhere on the system |
| Exports | Who ran an export, when, and where the files went, including USB drives (observed, not policed) |
| Users | Accounts, groups, passwords and admin rights created or changed |
| Configuration | System settings, software installs, kernel modules and the audit settings themselves |
| Time | Clock and time-zone changes; routine time-sync corrections are filtered out |
| Devices | USB devices connected or removed, with maker, model and serial number |

To avoid slowing instrument runs, the rules never watch file *reads*. The kernel audit queue is sized generously (boot with `audit=1 audit_backlog_limit=8192`).

**Known gap:** actions done by a system service rather than a person (for example, formatting a drive through the Disks app) are recorded without a person’s name, or not at all. Opening the tool is recorded under the person’s name.

## Daily archive, manifest and anchors

One scheduled job runs just after midnight UTC, and also at every startup, so a day missed while the computer was off is picked up at the next boot. Each run does three things.

1. **Archive.** It tells auditd to start a new log file and keeps the closed one, named by its first and last event times, in the audit log folder. auditd is set to `keep_logs`, so it never deletes old files. This folder is the archive; there is no second local copy.
2. **Manifest.** It adds one line to the manifest: date, file name, size, event count, and first and last event time. Lines are only ever added, never edited.
3. **Anchor.** It writes a dated copy of the manifest to the network share. The share can be added to but not edited, so the anchors act as an outside witness: a manifest rewritten on the lab system no longer matches them.

**If the computer is off at midnight**

- The systemd timer uses `Persistent=true`, so a missed run happens as soon as the computer starts.
- Each run archives every closed log file not yet in the manifest, so nothing is skipped however many days were missed.
- A log file that spans several days shows its real first and last event times. A day with no line had no activity; the reason (for example, the system was off) shows in the boot and shutdown events.

Example manifest line:

```
2026-12-01 | audit_20261201T000000Z_to_20261201T235959Z.log | 52,907,446 bytes | 67,110 events | 00:00:00 to 23:59:59 UTC
```

The raw log files are the original record; everything the viewer shows is built from them. Deleting expired files at the end of the retention period is a documented, approved action under the site’s records procedure, never automatic.

## Records to order

The reviewer logs in at the instrument or by remote desktop and opens the read-only viewer from the applications menu. It asks for an administrator password once.

- **Overview first:** a count per category, with exceptions marked and listed first. One click opens a category. Results come in pages of 500.
- **Filters:** period, time of day (for example, after hours only), person, session, category, text search, and folders to hide. Routine noise can be hidden with one tick.
- **Data source shown:** every view names its archive files and states whether the manifest matches the latest anchor.
- **Current to the moment:** results include today’s live log.
- **Read-only:** the viewer can’t change or delete anything in the archive.

**Unscheduled exports.** A filtered view can be saved as CSV or text, to a place the reviewer chooses. These exports are labeled non-GMP: they are working material, not the record of review. The GMP Audit Trail Report is written and signed in the central qualified system.

| ALCOA+ attribute | How each event meets it |
| --- | --- |
| Attributable | Logged-in person, session and access route on every event |
| Legible | Plain-language columns beside the coded fields |
| Contemporaneous | Recorded by the kernel when the action happens |
| Original | Traced to its archive file through the manifest |
| Accurate | Manifest size and event count, checked against the anchors |
| Complete | Every closed log file is kept; nothing is deleted after capture |
| Consistent | One format for all events; times in UTC with local time shown |
| Enduring | Log files kept for the retention period |
| Available | On-screen records to order for any retained period |

## Data loss prevention

An earlier in-house attempt could fail before getting this far: capture the right events, then lose them to default settings. Each default below is changed once at installation, so records aren't lost that way, and no ongoing maintenance is needed.

| Default behavior | In this design |
| --- | --- |
| auditd keeps five 8 MB files (40 MB) and deletes the oldest | Logs are never deleted (`max_log_file_action = keep_logs`) |
| A low disk silently pauses logging while the instrument keeps running | Early disk warning; the last-resort action is decided with QA |
| The kernel holds only 64 events before auditd starts at boot | Boot with `audit=1 audit_backlog_limit=8192` |
| Missed days if the computer is off at midnight | The daily job also runs at every startup and catches up |
| No proof the history wasn’t changed | Daily manifest (sizes and event counts), plus anchor copies off the system that must match it |
| Login history in other system logs ages out in weeks | Rely only on auditd events |
| Numeric user IDs can be reused | Never reuse user IDs |

The audit log folder should be on its own filesystem, sized for the full retention period, so instrument data can never fill it.

## Change control for the app itself

The audit trail app records its own release notes. Every change gets a version number and an entry in a running change history, and the version shows in the app, the QC script and the QC protocol. Each version is checked by an automated QC script (installation checks plus live tests) and a manual QC protocol before use.

## Validation and open questions

**Challenge tests**

- [ ] Delete, overwrite and export a test file through the vendor software; the viewer names the right person
- [ ] Full-size instrument run; no slowdown and no dropped audit events
- [ ] Log in by each access route; each appears with its route and the programs launched
- [ ] Create, change and disable a user; all three appear
- [ ] Change the clock and the time source; both appear
- [ ] Connect and remove a USB drive; both appear with its serial number
- [ ] Edit the manifest on a test copy; it no longer matches the anchors
- [ ] Show records to order for an old period

**Safety notes**

- Don’t set disk-full actions to `halt` on the live instrument without a QA risk assessment. A halt mid-run can cost samples.
- Install only during planned downtime, and run the first full-size test on a non-GMP run.

**Open questions**

- Which Linux distribution and version does the instrument run (`cat /etc/os-release`)? Check its end-of-life date: a release past it gets no security updates.
- How large must the audit log filesystem be for the full retention period?
- Does the vendor software act under the operator’s own account? Test: delete a file through it and check `auid`. If it runs under a shared account, the audit trail can’t name the person.
- Where should the anchors go on the share, and who can read them?
