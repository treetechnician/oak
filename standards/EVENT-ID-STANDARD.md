# Event ID Standard 1.0 (draft)

**Project:** Audit Trail (home prototype)
**Status:** draft for review. Approved decisions are marked ✔ with date.
**Date:** 5 December 2026

## 1. Purpose

Give every event recorded by every application in this project one ID that is:

- **unique** across all systems, applications and copies of an application;
- **serial**: numbered without gaps within its source, so a missing event is visible;
- **tamper-evident**: chained by fingerprints, so an edited, deleted or reordered event breaks the chain at that point;
- **stable**: never changed, reused or renumbered, including when trails are merged into one central store.

This lets all audit trail data be centralized and serialized while each event can still be traced to exactly one source.

## 2. Scope

- Applies to the **home prototype** applications of this project, built to demonstrate "what could be" (✔ 5 Dec 2026).
- **Does not apply to the qualified work instrument.** Adopting it there would be a change to a qualified system and would go through change control, a revalidation assessment and documented testing.

## 3. ID format

```
POPOS1-ATL-01-000000184233
│      │   │  └ SEQUENCE  12 digits, zero-padded, starts at 000000000001
│      │   └ INSTANCE    2 digits, 01-99: which copy of the application on that system
│      └ APPLICATION     3 capital letters
└ SYSTEM                 2-8 capital letters or digits
```

- Pattern: `^[A-Z0-9]{2,8}-[A-Z]{3}-[0-9]{2}-[0-9]{12}$`
- The first three parts together are the **source**, e.g. `POPOS1-ATL-01`. Each source has exactly one sequence and one hash chain.
- IDs sort correctly as text within a source.

## 4. Registry

All codes are registered in `event-id-registry.csv` before first use. A code is **never reused**, even after it is retired.

| Type | Code | Name | Status |
| --- | --- | --- | --- |
| System | `POPOS1` | Home Pop!_OS PC | ✔ approved 5 Dec 2026 |
| System | `WINLAP1` | Windows 11 Home laptop | ✔ approved 5 Dec 2026 |
| Application | `ATL` | Audit trail, Linux (capture, archive, viewer) | ✔ approved 5 Dec 2026 |
| Application | `GIT` | Game input trail (recorder and in-game logger) | ✔ approved 5 Dec 2026 |
| Application | `GAC` | Game access control | ✔ approved 5 Dec 2026 |
| Application | `ATW` | Audit trail, Windows edition | ✔ approved 6 Dec 2026 |

The AI review summarizer reads events and produces no events of its own, so it needs no code.

## 5. Sequence rules

1. Each source starts at `000000000001` and adds 1 per event.
2. The sequence is **never reset, reused or skipped on purpose**. It continues across restarts, reboots and upgrades.
3. The next number is kept in a state file owned by the application's service account (root on Linux, SYSTEM on Windows), written to disk before the event counts as recorded.
4. If an application stops between taking a number and writing the event (power loss, crash), it writes a **gap event** at the next start, naming the missing number(s) and the reason "not written: application stopped". A gap is never hidden.
5. If an application's state file is lost (reinstall, disk failure), the copy gets a **new instance number**. It never restarts the old one.

## 6. Hash chain

Every event carries two fingerprints (SHA-256, lowercase hex):

- `prev_hash`: the `hash` of the previous event from the same source.
- `hash`: SHA-256 of the event's **chain text** (below).

**Chain text:** the event's core fields (section 7) in the order listed, joined by a single tab, UTF-8, with no trailing newline. In values, a backslash becomes `\\`, a tab `\t`, a newline `\n` and a carriage return `\r`. This is simple to reproduce in Python, PowerShell or Bash.

**First event of a source:** `prev_hash` is the SHA-256 of the text `GENESIS<TAB><source><TAB><UTC creation time>`, e.g. `GENESIS	POPOS1-ATL-01	2026-12-20T15:00:00.000Z`. The genesis text is recorded in the registry.

**Verification:** for each source, recompute every `hash` and check that each `prev_hash` equals the previous event's `hash`, and that sequence numbers run without gaps (gap events excepted). The first failing event ID is reported.

**Protecting the end of the chain:** a chain alone can't show that its newest events were removed. So the existing manifest-and-anchor mechanism also records, for each source, the latest event ID and its `hash` at each anchor. Removing events after an anchor is then detectable.

## 7. Core fields

Every event record, in every application, starts with these fields in this order:

| # | Field | Example | Notes |
| --- | --- | --- | --- |
| 1 | `event_id` | `POPOS1-ATL-01-000000184233` | Section 3 |
| 2 | `time_utc` | `2026-12-05T17:59:46.123Z` | ISO 8601, milliseconds, UTC |
| 3 | `utc_offset` | `-05:00` | Local offset when recorded |
| 4 | `person` | `vacation` | Account the event is attributed to; `system` if none |
| 5 | `action` | `authenticated` | |
| 6 | `object` | `vacation` | What it was done to |
| 7 | `result` | `success` | `success`, `failed`, or empty if not applicable |
| 8 | `source_ref` | `audit(1796493586.123:4521)` | The originating tool's own record ID, if any (auditd serial, Windows record number, game log line) |
| 9 | `prev_hash` | 64 hex characters | Section 6 |
| 10 | `hash` | 64 hex characters | Section 6; not part of its own chain text |

Application-specific fields follow the core fields and are included in the chain text after field 9.

## 7a. Exports

Viewer exports include `event_id` as the **first column**. They may include `prev_hash` and `hash` so a reviewer can verify an export independently. Consumers such as the AI review summarizer cite `event_id`.

## 8. Clocks

Correct clocks are a **maintenance matter, assessed from the audit trails themselves** (✔ 5 Dec 2026). So:

- each application records, at startup and whenever it changes, the clock's sync status and any time change it can see (e.g. a manual clock change);
- within one source, the **sequence is the authoritative order**; time is informative;
- across sources, merged views sort by `time_utc` and then `event_id`. A reviewer who finds out-of-order times across sources treats it as a clock finding.

## 9. Centralization

- A central store keeps IDs, fields and fingerprints exactly as received. It never renumbers, rewrites or re-chains.
- The same ID arriving twice is stored once if identical, and flagged if different.
- Each source's chain is verified on arrival and at review.

## 10. Previous data

The previous generation's archives are **retired before the new generation launches** (✔ 5 Dec 2026), not converted. Retirement is:

- done only after the new generation has passed its tests and is running;
- recorded in the change history: which archives, how many, their date range, and the manifest fingerprint of the final set;
- done deliberately and once, by the administrator.

## 11. Adoption order (✔ 5 Dec 2026)

1. This standard and the registry.
2. New programs: the AI review summarizer (cites `event_id` once exports carry it, and line numbers until then), and game access control (built on the standard from the start).
3. Game input trail 0.3.0.
4. Linux audit trail viewer 0.9.3 / 1.0: `event_id` column, with a QC re-test.
5. Windows edition.

## 12. Change history

| Version | Date | Change |
| --- | --- | --- |
| 1.0 draft | 6 Dec 2026 | Application code ATW (Windows edition) approved. |
| 1.0 draft | 5 Dec 2026 | First draft. Decisions approved: staged adoption, hash chain included, system and application codes POPOS1, WINLAP1, ATL, GIT, GAC; clocks a maintenance matter assessed from the trails; old archives retired at launch. |
