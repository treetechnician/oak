# Slide deck

[← Back to the directory](../README.md)

**In-House Audit Trail for the CentOS Prototype Instrument** — 12 slides, about 8 minutes. Speaker notes are under each slide.

Slides 4, 6 and 8 are illustrations of the viewer with made-up sample data, not screenshots. Real screenshots are in [`../screenshots/`](../screenshots/).

## Slides

1. [An in-house audit trail for the CentOS prototype instrument](#slide-1)
2. [The prototype instrument records data but keeps no audit trail](#slide-2)
3. [Two parts, qualified on the instrument](#slide-3)
4. [One window: filters, summary and records](#slide-4)
5. [Modern access attempt review](#slide-5)
6. [One session, every program, one named person](#slide-6)
7. [Data loss prevention: history is kept, gaps catch up, changes are detectable](#slide-7)
8. [Every view names its source and checks it](#slide-8)
9. [Reviewers get records to order, on screen, in a read-only app](#slide-9)
10. [Evidence from the prototype: 84 of 87 QC checks passed](#slide-10)
11. [Pilot it on the prototype instrument under change control](#slide-11)
12. [A misunderstanding produced a dated software history](#slide-12)

<a id="slide-1"></a>
### 1. An in-house audit trail for the CentOS prototype instrument

![Slide 1: An in-house audit trail for the CentOS prototype instrument](images/01-cover.png)

> **Speaker notes:** Five to ten minutes. The ask comes at the end: approval to pilot this on the prototype instrument under change control. Everything shown runs today on a home prototype; nothing has touched a GMP system yet.

---

<a id="slide-2"></a>
### 2. The prototype instrument records data but keeps no audit trail

![Slide 2: The prototype instrument records data but keeps no audit trail](images/02-problem.png)

> **Speaker notes:** Hundreds of our applications are old but have audit trails. This one is new and has none, and the vendor won't add one. A previous in-house attempt proved the capture was possible; it failed on retention, so retention is the design's first concern.

---

<a id="slide-3"></a>
### 3. Two parts, qualified on the instrument

![Slide 3: Two parts, qualified on the instrument](images/03-approach.png)

> **Speaker notes:** The vendor application is untouched. Everything lives on the instrument PC so it can be qualified in place. The only thing leaving the system is a small daily text file, the manifest anchor. Anything exported from the viewer on demand (an unscheduled export) is labeled as a non-GMP document: it is working material for the reviewer, not the record of review. And the scope is the whole computer: anything a person does on the qualified system is observed, whether or not it happens inside the GMP application. The app documents itself as it is developed: each version gets an entry in a running change history, and the version number shows in the app, the QC script and the QC protocol.

---

<a id="slide-4"></a>
### 4. One window: filters, summary and records

![Slide 4: One window: filters, summary and records](images/04-app-main.png)

> **Speaker notes:** This is a drawing of the viewer’s layout with made-up sample data, not a screenshot. Swap in a real screenshot from the home build before presenting. Point out: the status line confirms when the data was last read; the category buttons give counts at a glance and filter with one click; exceptions are labeled in words; the reviewer chooses where each export is saved.

---

<a id="slide-5"></a>
### 5. Modern access attempt review

![Slide 5: Modern access attempt review](images/05-records.png)

> **Speaker notes:** Traditional access review counts failed login attempts. That says little about what happened once someone was in. Modern access attempt review asks: who got in, by which route, and what did they run? On a qualified system, any program matters: a terminal, a file manager or a copy command can change data as easily as the GMP application can. The prototype also records printing and network connections, which can be switched off on the instrument if not wanted.

---

<a id="slide-6"></a>
### 6. One session, every program, one named person

![Slide 6: One session, every program, one named person](images/06-app-session.png)

> **Speaker notes:** Illustration with made-up sample data; replace with a screenshot of a session filter on the home build. The point: none of these actions happened inside the instrument software, and all of them would be invisible to an audit trail built into that software.

---

<a id="slide-7"></a>
### 7. Data loss prevention: history is kept, gaps catch up, changes are detectable

![Slide 7: Data loss prevention: history is kept, gaps catch up, changes are detectable](images/07-retention.png)

> **Speaker notes:** Each row is a default that loses audit data without any error. The prototype’s QC checks confirm each setting is in place, that every archived file is listed in the manifest with the right size, and that the manifest still matches every anchor on the share.

---

<a id="slide-8"></a>
### 8. Every view names its source and checks it

![Slide 8: Every view names its source and checks it](images/08-app-source.png)

> **Speaker notes:** Illustration with made-up sample data; replace with a screenshot of the data source panel. This is how a reviewer knows the records on screen are complete: the archive, the manifest and the off-system anchor must agree.

---

<a id="slide-9"></a>
### 9. Reviewers get records to order, on screen, in a read-only app

![Slide 9: Reviewers get records to order, on screen, in a read-only app](images/09-review.png)

> **Speaker notes:** The app opens from the menu, asks for a password once, and can’t change anything. Exceptions are failed logins, deletes, user, configuration, time and device changes. The reviewer chooses where each export is saved. The tool supplies records; the qualified report is still produced and signed in the central system.

---

<a id="slide-10"></a>
### 10. Evidence from the prototype: 84 of 87 QC checks passed

![Slide 10: Evidence from the prototype: 84 of 87 QC checks passed](images/10-proof.png)

> **Speaker notes:** If the re-run after the 0.9.2 fix is complete, replace the headline with its result. The manual protocol is part done; finish the USB-drive test before presenting it as complete. All results are from the home prototype on Pop!_OS 24.04, not the instrument.

---

<a id="slide-11"></a>
### 11. Pilot it on the prototype instrument under change control

![Slide 11: Pilot it on the prototype instrument under change control](images/11-next.png)

> **Speaker notes:** The fourth decision matters most: if the vendor software runs under a shared account, every action is attributed to that account and the audit trail can’t name the person. Install only during planned downtime, never mid-run; the change puts the system briefly into a restart.

---

<a id="slide-12"></a>
### 12. A misunderstanding produced a dated software history

![Slide 12: A misunderstanding produced a dated software history](images/12-bonus.png)

> **Speaker notes:** The request was for a running record of changes to the audit trail app itself; that now exists as the change history. The first attempt misread it and built a history of every software change on the computer instead. The dates are what make it useful on a qualified instrument: periodic review can check that each installed update falls inside an approved change window, spot anything installed outside change control, and show which software versions were in place when a given run was acquired. It hasn’t been decided whether it stays in the pilot.

---

## Other files

- `index.html`: the whole deck as one web page. GitHub shows it as code; download it and open it in a browser to view it.
- `source/`: the deck's source files (`deck.json`, `deck.css`, `slides/*.html`).
