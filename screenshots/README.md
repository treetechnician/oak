# Screenshots: the foundation

[← Back to the front page](../README.md) · [Screenshots of the next generation](next-generation/README.md)

The audit trail viewer on Linux (Pop!_OS 24.04, version 0.9.2) and the one-off Windows 11 Home edition, captured 1 and 2 December 2026.

### 1. Linux: in the app launcher

![Linux: in the app launcher](1%20App%20launcher.png)

The viewer installs as an ordinary desktop app, with its version number in the name.

### 2. Linux: opening the viewer

![Linux: opening the viewer](2%20Logon%20Access%20%28cropped%29.png)

The viewer asks for an administrator password once before it reads the audit records. The status line at the top shows it working.

### 3. Linux: reading the logs

![Linux: reading the logs](3%20Loading%20%28cropped%29.png)

While it reads and filters the logs, the status line counts the seconds and the progress bar moves. Nothing can be changed while it works.

### 4. Linux: custom date range, one person, access only

![Linux: custom date range, one person, access only](4%20Custom%20date%20range%20%28cropped%29.png)

A custom period, filtered to the access category and one person. The data source panel lists the archive files the view came from and confirms the manifest matches the latest anchor.

### 5. Linux: unscheduled export as text

![Linux: unscheduled export as text](5%20Unscheduled%20audit%20trail%20export%20as%20text.png)

The header labels the export “not a GMP record” and lists the viewer version, the period, the filters used and the manifest line of every log file the records came from.

### 6. Linux: unscheduled export as CSV

![Linux: unscheduled export as CSV](6%20Unshceduled%20audit%20trail%20export%20as%20csv.png)

The same export as CSV, opened in a spreadsheet, carrying the same non-GMP label and source list above the records.

### 7. Windows: the installer checking itself

![Windows: the installer checking itself](7%20Windows%20installer%20error%20check.png)

The Windows installer ends by checking its own work and running live tests: it starts a program, writes and deletes a test file, and writes to a USB drive, then looks for each event. 52 of 53 passed. The one failure, the USB test, most likely looked too soon: the viewer shows removable-drive events recorded that day.

### 8. Windows: the viewer running on Windows 11 Home

![Windows: the viewer running on Windows 11 Home](8%20Windows%20Successful.png)

The same design on Windows: the data source box confirms the manifest matches the latest anchor and carries the prototype disclaimer, category counts run across the top, and every program started is listed with its command line.

### 9. Linux: system software history report

![Linux: system software history report](9%20Front%20page%20of%20system%20software%20history%20report.png)

The unintended feature: a dated history of every package, app and firmware change on the computer, exported to Word. The footer marks it “Not a GMP record.”
