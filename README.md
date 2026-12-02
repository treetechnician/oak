# In-House Audit Trail

An in-house audit trail for a CentOS-based prototype lab instrument whose vendor software has none (21 CFR Part 11, §11.10(e)). It uses Linux’s built-in audit system (auditd) plus one daily archive job, and a read-only viewer for reviewers. A working prototype runs on Pop!_OS 24.04.

- 📄 **[Design plan](design-plan/design-plan.md)**: architecture diagram, what is recorded, the daily archive, manifest and anchors, and how audit data loss is prevented
- 📊 **[Slide deck (PDF)](slides/slide-deck.pdf)**: the 12-slide proposal for the team
- 📝 **[Change history (PDF)](change-history/change-history.pdf)**: every version of the app, what was asked for, what changed, and how it was checked (current version 0.9.2)

## Screenshots

The audit trail viewer running on the Pop!_OS prototype.

### Opening the viewer

![Opening the viewer](screenshots/1%20Logon%20Access%20%28cropped%29.png)

The viewer opens from the applications menu and asks for an administrator password once before it reads the audit records. The status line at the top shows it working.

### Reading the logs

![Reading the logs](screenshots/2%20Loading%20%28cropped%29.png)

While it reads and filters the logs, the status line counts the seconds and the progress bar moves. Nothing can be changed while it works.

### Custom date range, one person, access only

![Custom date range, one person, access only](screenshots/3%20Custom%20date%20range%20%28cropped%29.png)

A custom period, filtered to the access category and one person. The data source panel lists the archive files the view came from and confirms the manifest matches the latest anchor.

### In the app launcher

![In the app launcher](screenshots/6%20App%20launcher.png)

The viewer installs as an ordinary desktop app, with its version number in the name.

### Unscheduled export as text

![Unscheduled export as text](screenshots/7%20Unscheduled%20audit%20trail%20export%20as%20text.png)

The header labels the export “not a GMP record” and lists the viewer version, the period, the filters used and the manifest line of every log file the records came from.

### Unscheduled export as CSV

![Unscheduled export as CSV](screenshots/8%20Unshceduled%20audit%20trail%20export%20as%20csv.png)

The same export as CSV, opened in a spreadsheet, carrying the same non-GMP label and source list above the records.

### System software history report

![System software history report](screenshots/9%20Front%20page%20of%20system%20software%20history%20report.png)

The unintended feature: a dated history of every package, app and firmware change on the computer, exported to Word. The footer marks it “Not a GMP record.”
