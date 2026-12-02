# In-House Audit Trail

A lab instrument running CentOS had no Part 11 audit trail: its vendor software doesn’t provide one, and an earlier in-house attempt captured the right events, then lost them to default log settings. This project closes that gap with the operating system’s own audit records, one daily archive job, and a read-only viewer for reviewers, without changing the vendor software or adding servers. It was designed, built, tested and documented on Linux, then deployed on Windows to show the design carries across platforms.

## At a glance

| | |
| --- | --- |
| **Requirement** | 21 CFR Part 11 §11.10(e): secure, time-stamped audit trails, kept as long as the records they cover |
| **Builds** | Linux prototype, version 0.9.2 (Pop!_OS 24.04) · Windows edition W0.1.0 (Windows 11 Home) |
| **Code** | Linux: 2,489 lines in 16 files · Windows: 1,134 lines in 5 PowerShell scripts |
| **Verification** | Linux: 87-check automated QC script and a 19-test manual QC protocol · Windows: 53 installation checks, including live tests |
| **Record keeping** | 16 versions logged in a running change history, each with what was asked for, what changed, and how it was checked |
| **Timeline** | 30 November to 2 December 2026 |

## What it accomplishes

- **Fixes the failure that sank the last attempt.** Each default that silently deleted audit history is changed once, at install. Logs are never deleted, missed days catch up at the next startup, and a filling disk raises an early warning well before logging could pause.
- **Makes the history checkable.** Every archived day gets a manifest line (size, event count, first and last event), and a dated copy of the manifest goes off the system. A rewritten manifest no longer matches its anchors, and the viewer checks this every time it opens.
- **Reviews access the modern way.** Not just failed logins: who got in, by which route, and every program they ran on the qualified system, not only the GMP application. Data-file deletes and overwrites, exports, USB devices, user accounts, configuration and clock changes are recorded too.
- **Gives reviewers records to order, not raw logs.** A read-only desktop viewer with filters by period, time of day, person, session, category and text, with exceptions flagged. Exports are labeled “not a GMP record” and list the exact archive files they came from.
- **Stays qualifiable.** Two parts, installed and qualified on the instrument itself, with no routine maintenance. A contemporaneous change history, automated and manual QC, and a printable source listing support qualification.
- **Carries across platforms.** The same design was rebuilt for Windows 11 Home in one day. It installed and checked itself: 52 of 53 checks passed, and events from the one failed test (USB writes) were in fact recorded, as the viewer shows.

## Documents

- 📄 **[Design plan](design-plan/design-plan.md)**: architecture diagram, what is recorded, the daily archive, manifest and anchors, and data loss prevention
- 📊 **[Slide deck (PDF)](slides/slide-deck.pdf)**: a 5-slide project summary ([original 12-slide proposal, archived](slides/archive/slide-deck-12-slide-proposal-2026-12-01.pdf))
- 📝 **[Change history (PDF)](change-history/change-history.pdf)**: every version, what was asked for, what changed, and how it was checked
- 🧾 **[Source listing, version 0.9.2 (PDF)](source-listing/source-listing-0.9.2.pdf)**: the complete Linux program, printed verbatim with line numbers for qualification review

## Known limitations

Stated plainly, so the results above can be read at their true weight:

- **Linux, USB writes:** in one test, a file copied to a USB drive did not appear under Exports. The likely cause is that drives mounted after the rules load aren’t watched; diagnosis is pending.
- **Both platforms:** actions carried out by a system service rather than a person (for example, formatting a drive through the Disks app) are recorded without a person’s name, or not at all.
- **Windows:** the USB live test reports a failure even though the events are recorded; the test checks too soon. The Windows edition is a one-off prototype and won’t be upgraded.
- **Linux, CSV export:** header lines above the records aren’t quoted, so spreadsheets split them at commas. The records themselves are unaffected. Fixed in the Windows edition.

## Screenshots

### 1. Linux: in the app launcher

![Linux: in the app launcher](screenshots/1%20App%20launcher.png)

The viewer installs as an ordinary desktop app, with its version number in the name.

### 2. Linux: opening the viewer

![Linux: opening the viewer](screenshots/2%20Logon%20Access%20%28cropped%29.png)

The viewer asks for an administrator password once before it reads the audit records. The status line at the top shows it working.

### 3. Linux: reading the logs

![Linux: reading the logs](screenshots/3%20Loading%20%28cropped%29.png)

While it reads and filters the logs, the status line counts the seconds and the progress bar moves. Nothing can be changed while it works.

### 4. Linux: custom date range, one person, access only

![Linux: custom date range, one person, access only](screenshots/4%20Custom%20date%20range%20%28cropped%29.png)

A custom period, filtered to the access category and one person. The data source panel lists the archive files the view came from and confirms the manifest matches the latest anchor.

### 5. Linux: unscheduled export as text

![Linux: unscheduled export as text](screenshots/5%20Unscheduled%20audit%20trail%20export%20as%20text.png)

The header labels the export “not a GMP record” and lists the viewer version, the period, the filters used and the manifest line of every log file the records came from.

### 6. Linux: unscheduled export as CSV

![Linux: unscheduled export as CSV](screenshots/6%20Unshceduled%20audit%20trail%20export%20as%20csv.png)

The same export as CSV, opened in a spreadsheet, carrying the same non-GMP label and source list above the records.

### 7. Windows: the installer checking itself

![Windows: the installer checking itself](screenshots/7%20Windows%20installer%20error%20check.png)

The Windows installer ends by checking its own work and running live tests: it starts a program, writes and deletes a test file, and writes to a USB drive, then looks for each event. 52 of 53 passed. The one failure, the USB test, most likely looked too soon: the viewer shows removable-drive events recorded that day.

### 8. Windows: the viewer running on Windows 11 Home

![Windows: the viewer running on Windows 11 Home](screenshots/8%20Windows%20Successful.png)

The same design on Windows: the data source box confirms the manifest matches the latest anchor and carries the prototype disclaimer, category counts run across the top, and every program started is listed with its command line.

### 9. Linux: system software history report

![Linux: system software history report](screenshots/9%20Front%20page%20of%20system%20software%20history%20report.png)

The unintended feature: a dated history of every package, app and firmware change on the computer, exported to Word. The footer marks it “Not a GMP record.”
