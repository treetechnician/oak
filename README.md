# In-House System-Customized AI Audit Trail with Data Owner User Group

*Philip Thompson · December 2026*

**FDA 21 CFR Part 11 audit trails, built in-house where the vendor provided none, and verified by challenge testing.**

🌐 [Project page](https://treetechnician.github.io/oak/) · 📄 [One-page summary](overview/one-page-summary.pdf) · 📊 [7-slide deck](slides/slide-deck.pdf) · 🗺️ [How the pieces fit](overview/architecture.png) · 🤖 [Meet the AI](overview/ai-reviewer.png) · 🏢 [If it were a lab](overview/lab-network.png) · 🕒 [How it was built](overview/timeline.png) · 📸 [Screenshots](screenshots/next-generation/README.md)

## The 30-second version

- **The problem.** An audit trail is the lasting record of who did what to regulated data, and when. A CentOS-based lab instrument kept none: its vendor provides no audit trail, and an earlier in-house attempt lost its records to default log settings.
- **The foundation.** The operating system's own audit records, a daily archive that is never deleted, a manifest with copies kept elsewhere, and a read-only viewer for reviewers. No vendor software changed, no new servers. Built on Linux, then rebuilt for Windows in a day.
- **Featuring the AI audit trail reviewer.** A local AI writes the daily audit trail review in plain English, citing the events behind every statement. [Meet the AI](#meet-the-ai-audit-trail-reviewer).
- **The next generation.** Four programs prototyped at home, with a video game standing in for a lab application: one event ID standard, Part 11-style access control with electronic signatures, a data trail of decisions and saved files, and AI-drafted review summaries checked by code.
- **Across operating systems.** Users and data access on **Linux** (Pop!_OS) are administered from **Windows** over SSH, in real time: the data owner can sign off a protected data file from Windows, and Linux records the change as made remotely, with its address.
- **The proof.** Each program was tested by deliberately doing the wrong thing, then checking that the trail caught it. Every decision, test and failure was logged as it happened.

## Verified by challenge testing

| | |
| --- | --- |
| **58 / 58** | development checks passed, including attempts to edit the trail and to erase protected data |
| **5 ×** | wrong passwords at the access gate: account locked, and the same five failures appear in two separately built trails |
| **10:30:34** | the second a save believed untouched was erased, found from the data trail with every version kept; save protection now blocks it |
| **177,317** | the AI's count; the true count was 177,316, and the code's number check failed the draft |

| A request approved by electronic signature | Recorded with a unique event ID | An erasure found, to the second |
| --- | --- | --- |
| ![Electronic signature](screenshots/next-generation/05-electronic-signature.png) | ![Recorded with event ID](screenshots/next-generation/06-recorded-with-event-id.png) | ![Data trail erasure](screenshots/next-generation/11-data-trail-erasure-found.png) |

📸 **[All 23 screenshots of the next generation, in the order things happened](screenshots/next-generation/README.md)**, including the lockout seen by two trails, decisions in the game's own words, the AI drafts and the [printable review report](screenshots/next-generation/review-report-2026-12-06.pdf).

## Meet the AI audit trail reviewer

The AI is the whole pipeline: code prepares the day's facts from the audit trail and checks the work, and a language model, **qwen3.5:4b**, running locally through Ollama, writes the review in plain English, citing the events behind every statement. The model is its face. The AI never sees raw log rows, leaves the computer, edits the audit trail, or approves, signs or decides: the reviewer signs off.

![Meet the AI audit trail reviewer](overview/ai-reviewer.png)

On 5 December the model wrote 177,317 where the facts said 177,316; the check flagged the review **CITATION CHECK FAILED**. Full details: [AI Review Summarizer](ai-review-summarizer/README.md).

## Part 1: the foundation, for the work instrument

| | |
| --- | --- |
| **Requirement** | 21 CFR Part 11 §11.10(e): secure, time-stamped audit trails, kept as long as the records they cover |
| **Builds** | Linux prototype, version 0.9.2 (Pop!_OS 24.04) · Windows edition W0.1.0 (Windows 11 Home) |
| **Code** | Linux: 2,489 lines in 16 files · Windows: 1,134 lines in 5 PowerShell scripts |
| **Verification** | Linux: 87-check automated QC script and a 19-test manual QC protocol · Windows: 53 installation checks, including live tests |
| **Record keeping** | 16 versions logged in a running change history, each with what was asked for, what changed, and how it was checked |
| **Timeline** | 30 November to 2 December 2026 (foundation) · 5 to 6 December 2026 (next generation) |

![The foundation's architecture, for the work instrument](design-plan/architecture.png)

- **Fixes the failure that sank the last attempt.** Each default that silently deleted audit history is changed once, at install. Logs are never deleted, missed days catch up at the next startup, and a filling disk raises an early warning well before logging could pause.
- **Makes the history checkable.** Every archived day gets a manifest line (size, event count, first and last event), and a dated copy of the manifest goes off the system. A rewritten manifest no longer matches its anchors, and the viewer checks this every time it opens.
- **Reviews access the modern way.** Not just failed logins: who got in, by which route, and every program they ran on the qualified system, not only the GMP application. Data-file deletes and overwrites, exports, USB devices, user accounts, configuration and clock changes are recorded too.
- **Gives reviewers records to order, not raw logs.** A read-only desktop viewer with filters by period, time of day, person, session, category and text, with exceptions flagged. Exports are labeled “not a GMP record” and list the exact archive files they came from.
- **Stays qualifiable.** Two parts, installed and qualified on the instrument itself, with no routine maintenance. A contemporaneous change history, automated and manual QC, and a printable source listing support qualification.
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
| 🔢 **[Event ID Standard](standards/EVENT-ID-STANDARD.md)** | 1.0 | One serial-numbered, hash-chained event ID for every record from every program (e.g. `POPOS1-GAC-01-000000000012`), so a missing or edited record shows. [Code registry](standards/event-id-registry.csv) | Adopted first by Game Access Control |
| 🔐 **[Game Access Control](game-access/README.md)** | 0.4.0 | Part 11-style access with three roles kept apart: operators, administrators, and a **data owner user group** who alone approve access to protected data files. Password at every start, signed changes with reason and meaning, lockout after 5 wrong passwords. Administered on Linux, or from Windows over SSH, with every remote change recorded as such. [Decisions](game-access/DECISIONS.md) | 32 + 26 + 24 + 17 development checks; challenge tests on Linux and from Windows |
| 🎮 **[Game Input Trail](game-trail/README.md)** | 0.2.2 | Records the decisions made inside the application, in its own words, through a listen-only UE4SS mod, plus every save file created, overwritten or deleted, with SHA-256 fingerprints and every version kept. [Decisions](game-trail/DECISIONS.md) | Two recorded play sessions, cross-checked against the other trails |
| 🤖 **[AI Review Summarizer](ai-review-summarizer/README.md)** | A0.2.2 | Drafts a reviewer's daily summary from a viewer export. Code computes the facts; a local model (Ollama, localhost only) only words them; every statement must cite event IDs, checked automatically. Every draft is labeled “AI-generated draft. Not a GMP record.” | 33 automated tests; a real miscount caught by the check |

## How it was built

![How it was built: one week, recorded as it happened](overview/timeline.png)

## Documents

- 📄 **[One-page summary (PDF, US Letter)](overview/one-page-summary.pdf)**: the whole project on one printable page
- 📊 **[Slide deck (PDF)](slides/slide-deck.pdf)**: a 5-slide summary of the whole project ([original 12-slide proposal, archived](slides/archive/slide-deck-12-slide-proposal-2026-12-01.pdf))
- 📐 **[Design plan](design-plan/design-plan.md)**: the foundation's architecture, what is recorded, the daily archive, manifest and anchors, and data loss prevention
- 📝 **[Change history (PDF)](change-history/change-history.pdf)**: every version of the foundation, what was asked for, what changed, and how it was checked
- 🧾 **[Source listing, version 0.9.2 (PDF)](source-listing/source-listing-0.9.2.pdf)**: the complete Linux program, printed verbatim with line numbers for qualification review
- 🗂️ **Decision logs**: [Game Access Control](game-access/DECISIONS.md) · [Game Input Trail](game-trail/DECISIONS.md)

## Stated plainly

This is a home prototype built to show what could be. Nothing here touches the qualified work instrument without change control, a revalidation assessment and documented testing. Known limitations, so the results above can be read at their true weight:

- **Linux, USB writes:** in one test, a file copied to a USB drive did not appear under Exports. The likely cause is that drives mounted after the rules load aren’t watched; diagnosis is pending.
- **Both platforms:** actions carried out by a system service rather than a person (for example, formatting a drive through the Disks app) are recorded without a person’s name, or not at all.
- **Windows:** the USB live test reports a failure even though the events are recorded; the test checks too soon. The Windows edition is a one-off prototype and won’t be upgraded.
- **Linux, CSV export:** header lines above the records aren’t quoted, so spreadsheets split them at commas. The records themselves are unaffected. Fixed in the Windows edition.
- **Next generation:** open items are listed in each program's README, for example some in-game choices that record no option, and AI drafts that can leave out why an item needs review.
