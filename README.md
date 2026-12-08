# In-House System-Customized AI Audit Trail with Data Owner User Group

*Philip Thompson · December 2026*

> **Now working (7 December 2026): real-time change control. Deviations found in minutes, not months.** Today a deviation waits for the periodic audit trail review. Approved Starfleet orders reach a panel beside the game, where status lights show each order's state. The existing AI audit trail review words what the captain did; the reconciler checks every decision against the orders and records a cited verdict, a proposed severity and any gaps it can't see, for Quality to confirm. Stopping the game is one possible response: in the first live test a prohibited choice froze the game 122 seconds later, until Quality released it with a signature. Next target: under 60 seconds. [One-page report](governance/stage7-allstop.pdf) · [Design plan](governance/design-plan.md) · [Decisions and findings](governance/DECISIONS.md)
>
> **Next steps, in order:** (1) get breach-to-verdict under 60 seconds; (2) close the game trail's blind spots ("Abandon.", crew report answers); (3) stage 8, the real run: one order of each type, every verdict confirmed by Quality, and the performance report printed. *Done 8 December: a warning before anyone signs an order the trail can't check.*

**Part 11-style audit trails, designed in-house where the vendor provided none, built at home and verified by challenge testing.**

🌐 [Project page](https://treetechnician.github.io/oak/) · 📄 [One-page summary](overview/one-page-summary.pdf) · 📊 [9-slide deck](slides/slide-deck.pdf) · 🗺️ [How the pieces fit](overview/architecture.png) · 🤖 [Meet the AI](overview/ai-reviewer.png) · 🏢 [If it were a lab](overview/lab-network.png) · 🕒 [How it was built](overview/timeline.png) · 📸 [Screenshots](screenshots/next-generation/README.md)

## The 30-second version

- **The problem.** An audit trail is the lasting record of who did what to regulated data, and when. A Linux-based lab instrument kept none, and its vendor provided none.
- **The foundation.** Designed for that instrument, then built and tested at home: the operating system's own audit records, a daily archive that is never deleted, a manifest with dated copies (anchors) meant for a network share, and a read-only viewer for reviewers. No vendor software changed, no new servers. Built on Linux, then rebuilt for Windows in a day. Not yet installed on the instrument.
- **Featuring the AI audit trail reviewer.** A local AI writes the daily audit trail review in plain English, citing the events behind every statement. Each review is a labelled draft; a person signs off. [Meet the AI](#meet-the-ai-audit-trail-reviewer).
- **The next generation.** Four programs prototyped at home, with a video game standing in for a lab application: one event ID standard, Part 11-style access control with electronic signatures, a data trail of decisions and saved files, and AI-drafted review summaries checked by code.
- **Across operating systems.** Users and data access on **Linux** (Pop!_OS) are administered from **Windows** over SSH, in real time, and Linux records each change as made remotely, with its address. An administrator did this live on 6 December; the data owner's remote sign-off passes development tests.
- **The proof.** Each program was tested by deliberately doing the wrong thing, then checking that the trail caught it. From the evening of 1 December on, every decision, test and failure was logged as it happened; the foundation's first versions were written up afterwards, and say so.

## Verified by challenge testing

| | |
| --- | --- |
| **58 / 58** | development checks passed at version 0.2.1 (32 access, 26 save protection), including attempts to edit the trail and to erase protected data |
| **5 ×** | wrong passwords at the access gate: account locked, and the same five failures appear in two separately built trails |
| **10:30:34** | the second a save believed untouched was erased, found from the data trail with every version kept; save protection now blocks it |
| **177,317** | the AI's count; the true count was 177,316, and the code's number check failed the draft |

| A request approved by electronic signature | Recorded with a unique event ID | An erasure found, to the second |
| --- | --- | --- |
| ![Electronic signature](screenshots/next-generation/05-electronic-signature.png) | ![Recorded with event ID](screenshots/next-generation/06-recorded-with-event-id.png) | ![Data trail erasure](screenshots/next-generation/11-data-trail-erasure-found.png) |

📸 **[All 23 screenshots of the next generation, in the order things happened](screenshots/next-generation/README.md)**, including the lockout seen by two trails, decisions in the game's own words, the AI drafts and the [printable review report](screenshots/next-generation/review-report-2026-12-06.pdf).

## Meet the AI audit trail reviewer

The AI is the whole pipeline: code prepares the day's facts from the audit trail and checks the work, and a language model, **qwen3.5:4b**, running locally through Ollama, writes the review in plain English, citing the events behind every statement. The model is its face. The AI never sees raw log rows, leaves the computer, edits the audit trail, or approves, signs or decides: the reviewer signs off. Every review is labelled “AI-generated draft. Not a GMP record.”

![Meet the AI audit trail reviewer](overview/ai-reviewer.png)

On 5 December the model wrote 177,317 where the facts said 177,316; the check flagged the review **CITATION CHECK FAILED**. Full details: [AI Review Summarizer](ai-review-summarizer/README.md).

## Part 1: the foundation, designed for the work instrument

| | |
| --- | --- |
| **Requirement** | 21 CFR Part 11 §11.10(e): secure, time-stamped audit trails, kept as long as the records they cover |
| **Builds** | Linux prototype, version 0.9.2 (Pop!_OS 24.04) · Windows edition W0.1.0 (Windows 11 Home) |
| **Code** | Linux: 2,489 lines in 16 files · Windows: 1,134 lines in 5 PowerShell scripts |
| **Verification** | Linux: automated check script, 89 of 89 passed on 0.9.2, 1 December ([results](change-history/qc-results-2026-12-01.txt)); 19-test manual protocol, carried out on paper · Windows: 53 installation checks, including live tests |
| **Record keeping** | 16 versions logged in a running change history, each with what was asked for, what changed, and how it was checked; late entries dated 6 December correct it |
| **Timeline** | 30 November to 2 December 2026 (foundation) · 5 to 6 December 2026 (next generation) |

![The foundation's architecture, as designed for the work instrument](design-plan/architecture.png)

- **Keeps every record.** An earlier in-house attempt could fail before getting this far: capture the right events, then lose them to default log settings. Here, each default that could silently delete audit history is changed once, at install. Logs are never deleted, missed days catch up at the next startup, and a filling disk raises an early warning well before logging could pause.
- **Makes the history checkable.** Every archived day gets a manifest line (size, event count, first and last event), and a dated copy of the manifest (an anchor) goes to a network share; at home, a separate folder stands in for it. A rewritten manifest no longer matches its anchors, and the viewer checks this every time it opens. The manifest holds sizes and counts, not fingerprints, so it shows a missing or resized file, not a same-size edit.
- **Reviews access the modern way.** Not just failed logins: who got in, by which route, and every program they ran on the qualified system, not only the GMP application. Data-file deletes and overwrites, exports, USB devices, user accounts, configuration and clock changes are recorded too.
- **Gives reviewers records to order, not raw logs.** A read-only desktop viewer with filters by period, time of day, person, session, category and text, with exceptions flagged. Exports are labeled “not a GMP record” and list the exact archive files they came from.
- **Designed to stay qualifiable.** Two parts, to be installed and qualified on the instrument itself, with no routine maintenance. A running change history, automated and manual tests, and a printable source listing support qualification.
- **Carries across platforms.** The same design was rebuilt for Windows 11 Home in one day. It installed and checked itself: 52 of 53 checks passed, and events from the one failed test (USB writes) were in fact recorded, as the viewer shows.

| The viewer: one person, access only | An export labeled "not a GMP record" | The same design on Windows 11 Home |
| --- | --- | --- |
| ![Custom date range](screenshots/4%20Custom%20date%20range%20%28cropped%29.png) | ![Export as text](screenshots/5%20Unscheduled%20audit%20trail%20export%20as%20text.png) | ![Windows viewer](screenshots/8%20Windows%20Successful.png) |

📸 **[All 9 screenshots of the foundation](screenshots/README.md)**, including the installer checking itself and the unintended feature: a software history report.

## Part 2: the next generation, prototyped at home

Built at home on Linux (Pop!_OS), administered from Windows 11, to show what could come next. A video game (*Star Trek: Voyager - Across the Unknown*) plays the part of a lab application, and its save files play the part of regulated data: safe to break, real enough to test. Home and test data only. Each program keeps a `DECISIONS.md`, a contemporaneous record of every decision, test and failure.

![How the next generation fits together](overview/architecture.png)

**If it were a lab** *(fictional scenario, not intended to represent an in-service network configuration)*. The six programs imagined across two lab buildings with their own firewalls, with System Administrators and Data Owners in buildings of their own, all on one guarded network.

![Fictional lab network](overview/lab-network.png)

**Permissions by user group.** Who may do what, in every application: Operator, System Administrator, Data Owner, Local Admin and System.

![Permissions by user group](overview/permissions.png)

**Network and data flow.** One encrypted way in, from the home network only: Windows reaches Linux by SSH on port 22, through the firewall and a single relay command. No audit data goes out.

![Network and data flow](overview/network.png)

| Program | Version | What it does | Tested |
| --- | --- | --- | --- |
| 🔢 **[Event ID Standard](standards/EVENT-ID-STANDARD.md)** | 1.0 (draft) | One serial-numbered, hash-chained event ID for every record from every program (e.g. `POPOS1-GAC-01-000000000012`), so a missing or edited record shows. [Code registry](standards/event-id-registry.csv) | Adopted first by Game Access Control |
| 🔐 **[Game Access Control](game-access/README.md)** | 0.4.0 | Part 11-style access with three roles kept apart: operators, administrators, and a **data owner user group** who alone approve access to protected data files. Password at every start, signed changes with reason and meaning, lockout after 5 wrong passwords. Administered on Linux, or from Windows over SSH, with every remote change recorded as such. [Decisions](game-access/DECISIONS.md) | 32 + 26 + 24 + 17 development checks; challenge tests on Linux and from Windows |
| 🎮 **[Game Input Trail](game-trail/README.md)** | 0.2.2 | Records the decisions made inside the application, in its own words, through a listen-only UE4SS mod, plus every save file created, overwritten or deleted, with SHA-256 fingerprints and every version kept. [Decisions](game-trail/DECISIONS.md) | Two recorded play sessions, cross-checked against the other trails |
| 🤖 **[AI Review Summarizer](ai-review-summarizer/README.md)** | A0.2.2 | Drafts a reviewer's daily summary from a viewer export. Code computes the facts; a local model (Ollama, localhost only) only words them; every statement must cite event IDs, checked automatically. Every draft is labeled “AI-generated draft. Not a GMP record.” | 33 automated tests; a real miscount caught by the check |

## How it was built

![How it was built: one week, from its own records](overview/timeline.png)

## Documents

- 📄 **[One-page summary (PDF, US Letter)](overview/one-page-summary.pdf)**: the whole project on one printable page
- 📊 **[Slide deck (PDF)](slides/slide-deck.pdf)**: a 9-slide summary of the whole project, with five habits for using AI at work
- 📐 **[Design plan](design-plan/design-plan.md)**: the foundation's architecture, what is recorded, the daily archive, manifest and anchors, and data loss prevention
- 📝 **[Change history (PDF)](change-history/change-history.pdf)**: every version of the foundation and of the AI review summarizer, what was asked for, what changed, and how it was checked, with late entries dated 6 December
- ✅ **[Automated check results, 0.9.2 (text)](change-history/qc-results-2026-12-01.txt)**: 89 of 89 passed, 1 December 2026, as the check script wrote them
- 🧾 **[Source listing, version 0.9.2 (PDF)](source-listing/source-listing-0.9.2.pdf)**: the complete Linux program, printed verbatim with line numbers for qualification review
- 🗂️ **Decision logs**: [Game Access Control](game-access/DECISIONS.md) · [Game Input Trail](game-trail/DECISIONS.md)

## Stated plainly

This is a home prototype built to show what could be. Nothing here touches the qualified work instrument without change control, a revalidation assessment and documented testing. Known limitations, so the results above can be read at their true weight:

- **Not yet on the instrument:** the foundation was designed for the work instrument, then built and tested at home only.
- **A supporting record:** the operating system's audit records show who, what and when, but not a changed file's previous contents or the reason for a change. At work they would support the GMP audit trail review, not replace it.
- **Anchors at home:** the anchors sit in a folder on the same computer, so someone with root rights could rewrite a trail and its anchors together. In a lab they go to a share that the system's own administrators can't change.
- **Reviewer rights:** reading the foundation's records needs an administrator's password today.
- **One person, several accounts:** separation of duties was shown between accounts, all held by one person. Test accounts have no full names, so signatures show account names.
- **Evidence levels:** the data owner's remote release passes development tests; on the real machine the data owner signed on Linux, and remote signing was shown by an administrator. The 58 checks were recorded at version 0.2.1; the save-protection test, updated for data owners in 0.4.0, is due a re-run. The 19 manual tests were carried out on paper and aren't online yet.
- **3D printer address (found in review, 6 December):** the home setting for the printer's address names this computer's own address, so some of its own connections show as "3d-printer". To be fixed in the next version.

- **Linux, USB writes:** in one test, a file copied to a USB drive did not appear under Exports. The likely cause is that drives mounted after the rules load aren’t watched; diagnosis is pending.
- **Both platforms:** actions carried out by a system service rather than a person (for example, formatting a drive through the Disks app) are recorded without a person’s name, or not at all.
- **Windows:** the USB live test reports a failure even though the events are recorded; the test checks too soon. The Windows edition is a one-off prototype and won’t be upgraded.
- **Linux, CSV export:** header lines above the records aren’t quoted, so spreadsheets split them at commas. The records themselves are unaffected. Fixed in the Windows edition.
- **Next generation:** open items are listed in each program's README, for example some in-game choices that record no option, and AI drafts that can leave out why an item needs review.
