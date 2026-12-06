# Screenshots: the next generation

[← Back to the front page](../../README.md)

Captured on the home Pop!_OS PC on 6 December 2026, in the order things happened. The stand-in application is the video game *Star Trek: Voyager - Across the Unknown*; its save files stand in for regulated data. The versions shown are those installed at the time: Game Access Control 0.1.0 and Game Input Trail 0.2.0 for 1 to 12, 0.2.1 for 13 to 19, Game Access Control 0.3.0 for 20 and 21, and 0.4.0 for 22 and 23, captured later the same day. Each image is cropped to the window that matters, and passwords being typed are hidden.

## Access: request, approval, signature

### 1. Installed like any other app

![App launcher](01-app-launcher.png)

Game Access Control (admin) and Game Input Trail sit in the system's app launcher beside Steam.

### 2. The gate: a password at every start

![Gate password prompt](02-gate-password.png)

When the game is launched from Steam, the gate asks for the player's own password first. Every attempt is recorded in the access trail.

### 3. Refused, then a request with a reason

![Refused, then access requested](03-refused-then-requested.png)

Right password, but no access yet: the game doesn't start. The player gives a reason and requests access; the request gets a number (REQ-20261206-001). Both are recorded.

### 4. The administrator sees the request

![Pending request in the admin tool](04-admin-pending-request.png)

In the admin tool, the request waits with who asked, when, and why. The administrator is a separate account from the player.

### 5. Approval is an electronic signature

![Electronic signature dialog](05-electronic-signature.png)

Approving names the signer, records the date and time at signing, states the meaning ("Approved: grant access to the game"), requires a reason, and asks for the administrator's password again (21 CFR 11.50 and 11.200).

### 6. Recorded with a unique event ID

![Recorded as POPOS1-GAC-01-000000000008](06-recorded-with-event-id.png)

The signed change is recorded as **POPOS1-GAC-01-000000000008**: system, program, instance and a gapless serial number, under the project's [Event ID Standard](../../standards/EVENT-ID-STANDARD.md).

### 7. The whole story in the access trail

![Access trail](07-access-trail.png)

Newest first: the service starting, the refused start, the request, the administrator signing in, and the signed grant, each with its event ID and signer.

## Challenge test: wrong passwords

### 8. Attempts counted, then locked

![Wrong passwords, then lockout](08-wrong-passwords-then-lockout.png)

Each wrong password counts down the attempts left. After five within 15 minutes, the account is locked, even for the right password.

### 9. Every attempt in the trail

![Lockout in the access trail](09-lockout-in-access-trail.png)

Wrong password 1 to 5 of 5, then "account locked out". The same five failures also appear in the separately built Linux audit trail (see 15).

### 10. Cleared only with a signature

![Lockout cleared with a signed change](10-lockout-cleared-with-signature.png)

Only an administrator can clear the lockout, with a reason and a signature, recorded as its own event.

## Data trail and save protection

### 11. An erasure found, to the second

![Game Input Trail showing slot 01 erased](11-data-trail-erasure-found.png)

A save believed untouched was missing. Filtering the data trail to save files for slot 01 showed all 7 files deleted at 10:30:34, each with its last SHA-256 fingerprint and a kept copy. This finding led to save protection.

### 12. Save protection at the gate

![Gate slot chooser](12-gate-slot-chooser.png)

After the password, the player chooses the one campaign save to play; the others stay locked. Erasing or overwriting a locked save needs an approved request.

## Decisions in the application's own words

### 13. What the data trail is for

![Decisions only](13-decisions-only.png)

The 07:55 session, filtered to **Decisions only**: 103 decisions recorded as they happened, in the game's own words, with what was chosen and what was offered. Recording decisions objectively, not clicks or keystrokes, was the reason for writing a listen-only mod.

## Checking the record

### 14. The hash chain verified

![Verify trail passed](14-verify-trail-passed.png)

**Verify trail** rechecks every event's hash chain, the gapless sequence of event IDs, and the anchors kept outside the trail: "PASSED - 57 events; hash chain, sequence and anchors intact". The check is itself recorded as an event.

### 15. The same lockout, seen by a second trail

![The same five failures in the Linux audit trail](15-same-lockout-in-linux-audit-trail.png)

The original Audit Trail Viewer, built for the work instrument and unchanged, shows five failed authentications by the access service at 10:40:07, :32, :37, :41 and :52. Game Access Control recorded wrong passwords 1 to 5 at 10:40:09, :35, :39, :42 and :55, each a second or three later, likely the system's built-in pause after a wrong password. Two separately built trails, neither aware of the other, agree.

## AI review drafts

### 16. A miscount caught by code

![AI draft with check failed](16-ai-draft-check-failed.png)

The local model wrote "177,317 file activity events"; the fact computed by the script says 177,316. The check found the number in none of the facts, and also caught 13 statements against a limit of 10, so the draft is marked **CITATION CHECK FAILED** at the top. Rendered from the draft file; key lines marked.

### 17. A draft that passed

![AI draft with check passed](17-ai-draft-check-passed.png)

Every draft opens with its label, the input file and its SHA-256, the model and settings, and the prompt version, so it can be repeated. Here all 17 citations were found in the input and in the facts. The second statement cites lines L20818 to L20825: the same five failed sign-ins as screenshot 15.

## The reviewer's report

### 18 and 19. A printable review report

![Review report, page 1](18-review-report-page-1.png)

![Review report, signature page](19-review-report-signature-page.png)

**Save review report** produces a US Letter report of the trail shown: when it was generated, the filter, the range of event IDs, the integrity result, every event, and lines for the reviewer's name, date and signature. **[The full report (PDF, 4 pages)](review-report-2026-12-06.pdf)**. In this published copy the Steam account number is removed from 6 save-folder paths.

## Remote administration from a Windows laptop (0.3.0)

### 20. A signed change, made from the laptop

![Signed change made remotely](20-remote-signed-change.png)

The Windows version of the admin tool, connected to the PC over SSH ("remotely over SSH to 192.168.0.103"). Revoking access still needs a reason, the administrator's password and a stated meaning; the PC records it as POPOS1-GAC-01-000000000070.

### 21. The PC knows where it came from

![Remote events in the access trail](21-remote-in-access-trail.png)

The PC's access trail records the sign-in and the signed change as "remote over SSH from 192.168.0.100", the laptop's address. The PC decides that itself, from the SSH connection, not from anything the laptop sends. The trail still verifies: 70 events, chain, sequence and anchors intact.

## The data owner user group (0.4.0)

### 22. An administrator can't open a data file

![Administrator refused](22-administrator-refused-on-data-file.png)

Signed in as the administrator, trying to approve a request to erase or overwrite save slot 02. The access service refuses: "Separation of duties: an administrator may not decide on access to data files." The refusal is recorded (POPOS1-GAC-01-000000000092).

### 23. The data owner can, and the record shows who decided

![Data owner's signed release in the access trail](23-data-owner-in-access-trail.png)

Signed in as the data owner, towner. Read from the bottom: the request (…0090), the administrator's refused attempt (…0092), the data owner's signed release (…0095, "slot 02 unlocked until the game next closes; signed as data owner"), and the trail verified: 95 events, chain, sequence and anchors intact. Columns trimmed to fit; nothing else changed.
