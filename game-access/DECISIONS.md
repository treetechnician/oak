# Game Access Control — design decisions

Part 11-style user permission controls for launching **Star Trek: Voyager - Across the Unknown** on the Pop!_OS PC, with an admin tool to change local user access. A running record of choices, kept for the follow-up presentation materials. Companion to the Game Input Trail (`../game-trail/`).

## A1. Goal and requirements (5 December 2026)

**Goal (user):** apply FDA-compliant user permission controls to accessing the game on this computer. **End goal:** be able to modify local user access permissions on the local system. This is also the first step toward the planned remote user administration program.

**21 CFR Part 11 requirements in scope:**

| Requirement | Section | How it applies |
| --- | --- | --- |
| Limit system access to authorized individuals | §11.10(d) | The game starts only for accounts granted access |
| Authority checks | §11.10(g) | Checked at every launch and before every permission change |
| Audit trail of changes, without obscuring earlier entries | §11.10(e) | Every launch attempt and every permission change recorded: who, when, old and new value, reason |
| Unique user IDs; no shared accounts | §11.100(a), §11.300(a) | One Linux account per person |
| Signature: name, date and time, meaning | §11.50 | Shown and recorded for each permission change |
| Two components (ID + password) | §11.200(a)(1) | Admin re-enters password for each change |
| Safeguards against unauthorized use; alert on attempts | §11.300(d) | Failed passwords counted, lockout, recorded |

## A2. Decisions (user, 5 December 2026, 19:30 ET)

| Question | Decision |
| --- | --- |
| Roles | **Two: Administrator and Player.** All reviewer permissions (reading the trails) belong to the Administrator |
| Test accounts | **Additional Linux accounts for testing are acceptable** |
| Launch check | **Check group membership and ask for the player's password at every game start** |
| Logging (19:32 ET) | **User access requests must be logged in a readable archive** |

## A3. Proposed design (for review)

- **Roles as Linux groups:** `stv-players` (may launch the game) and `trail-admins` (may change access and read all trails).
- **Separation of duties:** the administrator and player roles are held by different accounts. An admin account granting access to a player account is what the trail should show.
- **Launch gate:** Steam launch option `game-gate %command%` (kept together with the UE4SS setting). At each start:
  1. a system password prompt asks for the **player's own** password, every time (no remembered approval);
  2. a root-owned helper checks membership of `stv-players` and the account's status (active, suspended);
  3. the attempt is written to a root-owned, read-only access trail: allowed, refused (not authorized), refused (wrong password), or cancelled;
  4. only then does the game start.
- **Password checks** use the system's own sign-in (PAM), so failed attempts count toward the system lockout policy (`faillock`).
- **Backstop:** file permissions so that removing the launch option doesn't bypass the gate. To be tested, because Steam updates the game as the logged-in user and must still be able to.
- **Access admin tool:** list users and their access; grant, suspend, restore and revoke. Each change requires a reason and the administrator's password (signature with name, date and time, meaning), is applied to the system (group membership), and is recorded in the access trail with the manifest-and-anchor chain used by the other trails.
- **Safety:** build and test with throwaway accounts first; keep a separate admin terminal open while permissions change, so a mistake can't lock the owner out.

## A4. Access requests and the readable archive (user requirement, 5 December 2026, 19:32 ET)

"User access requests" covers two things, both logged:

1. **Requests for access:** a player account asks for access (or for access to be restored), with a reason. The request stays *pending* until an administrator approves or rejects it with their signature. Request, decision and the change applied are linked by one request number, so each grant can be traced back to who asked, why, and who approved it.
2. **Requests to start the game:** every launch attempt, with its result (allowed; refused: not authorized, suspended, wrong password, locked out; cancelled).

**Readable archive:**
- Plain-text CSV files that open in any text editor or spreadsheet, written as events happen and archived read-only (root-owned, readable by administrators only), with a manifest and dated anchor copies as in the other trails.
- Each line is self-explanatory: local and UTC time, account, full name, event, result, reason, and for signed actions the signer's name and the meaning of the signature.
- An administrator viewer to browse and filter (by user, date, result), with **Export** and a **printable report** (US Letter, black and white) for review sign-off.
- Nothing is edited or deleted: a correction is a new entry that refers to the one it corrects.

## A5. Design approved (user, 5 December 2026, 19:33 ET)

Sections A2 to A4 approved as written: two roles (Administrator with all reviewer rights, Player), test accounts allowed, group check plus password at every game start, and both kinds of access request logged in a readable, read-only archive with a viewer and printable review report.

**Next step when work resumes:** create a test administrator and a test player account, then test the open questions below before building.

## Open questions

- Does COSMIC (Pop!_OS 24.04) show the system password prompt correctly when the game is launched from Steam? Test first.
- Can a second Linux account use the same Steam library (`/mnt/babyyoda/SteamLibrary`) with its own Steam login? File permissions on the library decide this.
- Lockout policy values (number of failed attempts, lockout time); site SOPs often use 3–5 attempts.

## A6. Build 0.1.0 (6 December 2026, from 10:10 ET)

Built on the approved design (A2 to A5) and the Event ID Standard 1.0 (adoption step 2).

| Choice | Decision | Why |
| --- | --- | --- |
| Who writes the trail | One root service (`gac-daemon`); the gate and admin tool only ask it, over a local socket that identifies the caller's account | One writer keeps the sequence gapless and the hash chain unbroken; no user program can write the trail |
| Password check | The system's own password check (PAM, `pam_unix` only) called by the service; the service counts failures and locks out | Every attempt, including wrong passwords, reaches the trail. With the standard system prompt (polkit) a wrong password never reaches anything that could record it |
| Lockout | 5 wrong passwords in 15 minutes locks the game and admin tool for 15 minutes; cleared by a signed change | §11.300(d); the computer's own sign-in isn't affected |
| Signature | Administrator's account plus password at every change, a required reason, and a fixed meaning per action; recorded with signer, full name, time and meaning | §11.50, §11.200(a)(1) |
| Separation of duties | An administrator can't change their own access or approve their own request; the installer refuses the same account as administrator and installer | The trail should show one account granting access to another |
| First player | Nobody is a player after install; the first grant goes through a request and a signed approval | So even the first grant is on the record |
| Gate bypass | The service watches for the game starting without an allowed start in the last 3 minutes, records it and stops it (`ENFORCE="stop"`) | The Steam account owns the game files, so file permissions can't stop it; this control works anyway |
| Changes outside the tool | Role-group changes made directly (e.g. `usermod` by root) are recorded as warnings | Detective control for administrator rights being used around the tool |
| Readable archive | CSV, root:trail-admins 0640; admin tool with filters, verification, CSV export and a US Letter review report with reviewer signature lines | A4 |

**Development test (build environment, 6 December 2026):** 32 of 32 checks passed using the real service, real system password checks and throwaway accounts: wrong password counted; no access refused; request with reason and ID; duplicate request refused; non-administrator refused at the admin tool; signature with wrong password refused; separation of duties enforced; reason required; signed grant applied to the group; allowed start; game start and close recorded; a game started without the gate recorded and stopped; lockout after repeated wrong passwords, refused even with the right password, cleared by a signed change; group change outside the tool recorded; trail verification; sequence continues after a restart; edited row, removed row and removed newest rows all detected. The two windows (gate and admin tool) couldn't be opened in the build environment; their first real use is the install test.

## A7. Install and gate tests on pop-os (6 December 2026, 10:20 to 10:47 ET)

- Installed with administrator `trailadmin`: all 8 installer checks passed. Trail genesis: `GENESIS POPOS1-GAC-01 2026-12-06T15:19:48.868Z`, recorded in the code registry.
- Steam launch option set to `WINEDLLOVERRIDES="dwmapi=n,b" gac-gate %command%`.
- Gate tests reported by the user as all working: refused with no access; access requested with a reason; request approved in the admin tool with a signature; start allowed; wrong passwords counted then the right one accepted; trail verified in the admin tool.
- First real use of both windows (gate and admin tool).

## A8. Idea under assessment: approval before a save is erased or overwritten (6 December 2026, 10:47 ET)

User's idea: erasing an existing game save should require an authorized request before the save can be overwritten. Game saves stand in for GMP data (user, 10:53).

Assessment (10:47): workable as **lock in advance, release only with a signed approval**; a mod can't pause the game for approval. Decisions (user, 10:50): **protect campaign saves only, not Q Trials**; cover **both** ways of erasing (the game's delete button and a new campaign over an old one).

Which slots are which (10:53): the user states there are 3 campaign and 3 Q Trials save slots. File evidence: profiles 00 and 02 hold numbered sector saves and a `SaveGamePlayer` file (campaign); 03, 04 and 05 each hold one save and a `MetaProgression` file (Q Trials); 01 held a campaign until the user's erasure test. Proposed: **campaign = 00, 01, 02; Q Trials = 03, 04, 05**, to be confirmed in the game's load screen.

## A9. Build 0.2.0: save protection (6 December 2026, from 10:55 ET)

The save folder is on ext4 (`findmnt`: `ext4 rw,nosuid,nodev,relatime`), so the Linux immutable flag (`chattr +i`) is used: it stops every change and deletion of a file, even by its owner, until root clears it.

| Choice | Decision |
| --- | --- |
| What is locked | Every file of campaign slots 00, 01, 02 (`CAMPAIGN_SLOTS`), whenever not in use. Q Trials (03, 04, 05) and the shared index file never |
| Playing | At the gate the player checks out one campaign slot (or none); only it is unlocked; all are relocked when the game closes, or after 3 minutes if the game never starts |
| Erase or overwrite of another slot | Request with a reason at the gate; the slot is released only by a signed administrator approval of that request (meaning "Approved: release campaign save slot for erase or overwrite"), until the game next closes. A release can't be made without a request, and an erase request can't be answered with "grant" |
| Erasing the checked-out slot | Detected at game close (older sector saves gone) and recorded as a warning; can't be prevented without blocking normal autosaves |

**Defect found in development and fixed before delivery:** the first test run showed a signed release being *applied* (files unlocked) but the trail write then failed on a missing label, so the change wasn't recorded. Fixed, and the service now checks every label before changing anything. Also fixed: a duplicate "slots locked" entry when a checkout expired after the game had already closed.

**Development test:** 23 of 23 slot checks passed on a real ext4 file system (loop-mounted image) with the real service and throwaway accounts: locked at start; Q Trials and index never locked; locked saves can't be erased or overwritten; checked-out slot writable while others stay locked; erasing the checked-out slot detected; relocked after the game; erase request needs a reason; wrong answer type and release without a request refused; signed release applied and recorded; released slot erasable, then closed and relocked; unused checkout relocked; trail verifies. The 0.1.0 test (32 checks) still passes.

Open: what the game does when it can't write a locked save (e.g. a new campaign started over a locked slot), and how Steam Cloud reacts; to be seen in the first real test.

## A10. Real-game challenge test of save protection (6 December 2026, about 11:05 to 11:17 ET)

Reported by the user. Gate: signed in, chose no campaign slot (intent: play Q Trials).

| Step | Result |
| --- | --- |
| Delete campaign #1 (slot 00) and #3 (slot 02) in the game, without approval | **Blocked.** The saves remained. The game's menus behaved as if they had been deleted, with no error message |
| Start a new campaign in the empty #2 (slot 01) | Allowed (nothing overwritten); it autosaved into slot #2 |
| Delete the new campaign #2 in the same session | **Succeeded**: its files were new and not yet locked (slots are locked when the game closes) |
| Delete #1 or #3 again | Still blocked |
| Play #1 or #3 | Not tried |

**Findings:**
1. **The block works, but the game fails silently.** The menu shows a deletion that didn't happen. The game also updates its shared index file (never locked), so after a restart it may list the protected campaigns wrongly. *Check:* restart and confirm #1 and #3 are still listed and load.
2. **Playing a campaign that isn't checked out will lose progress silently**, because its saves can't be written and the game won't say so. This is a usability risk, not a data-integrity one (existing data is protected). *Check:* load #3 without checking it out, play to an autosave, quit, and see whether the progress is gone.
3. **Gap: a new campaign started in an empty slot without a checkout can be erased in the same session without approval.** Decision needed (see the next entry).

## A11. Decisions on the challenge-test findings (user, 6 December 2026, 11:20 ET) and build 0.2.1

- **Gap (finding 3): option B chosen.** A new campaign started in an empty slot without a checkout may be erased in the same session without approval, as data entered and cancelled before it was ever kept; the service records it as "campaign created and erased in the same session" (result "allowed"). A new campaign that is kept is recorded as "new campaign created in an empty slot" and locked when the game closes. (Option A, locking new campaigns at once, was not chosen.)
- **Finding 2: gate warning accepted.** Choosing no slot now shows that progress in an existing campaign won't be saved, and needs a second press of Play.
- **Development test:** slot tests 26 of 26 (3 new: created-and-erased allowed, recorded; kept and recorded and locked), access tests 32 of 32.
- Still to check in the real game (finding 1 and 2): after a restart, #1 and #3 still listed and loadable; playing a campaign that isn't checked out loses its progress.

## A12. Challenge test completed (user, 6 December 2026, about 11:20 to 11:30 ET; version 0.2.1)

| Check | Result |
| --- | --- |
| Lost-progress check: chose no slot at the gate ("Q Trials"), then played campaign #3 to an autosave, then saved manually, then quit | **Progress not saved**, as predicted (finding 2). At the next start the gate listed campaign #3's last save as hours earlier; loading #3 showed the challenge progress was not there. The protected save was not overwritten |
| Restart check: chose campaign #2's slot, loaded #3 only to inspect it | #3 still listed and loaded normally after the blocked deletions (finding 1 resolved for #3) |

**Conclusion:** the protected campaign could not be overwritten by playing it without a checkout, nor deleted without approval. The gate's slot list (last saved time) gave the player independent evidence of that. The cost is that progress made without a checkout is silently lost, which the 0.2.1 warning at the gate now states before play.

## A13. Remote administration from the Windows laptop (6 December 2026, 13:30 ET; version 0.3.0)

**Request (user):** administer the game's user permissions on the Pop!_OS PC from the Windows laptop used for the Windows edition.

**Decisions (user, 13:32 ET):**

| Question | Choice | Not chosen |
| --- | --- | --- |
| How the laptop reaches the PC | **SSH tunnel**: encrypted, key-only, the access service stays unexposed | A web admin page (a new network-facing program with its own sign-in and certificates) |
| Tool on the laptop | **Windowed app**, like the admin tool on the PC | Command line only |
| Where | **Same home network only** | Away from home (would need a VPN) |
| What may be done remotely | **Everything the admin tool does** | Review only |

**Design (0.3.0):**
- The laptop's key can run only `gac-relay` (forced command, `restrict`), which passes one JSON request per line to the local socket. The SSH server allows only the administrator, only from the home network, only by key; no root, no forwarding of any kind.
- The service decides whether a caller is remote from the kernel's view: the calling process must be the relay, with sshd as an ancestor; the laptop's address comes from SSH_CONNECTION set by sshd. Nothing the caller sends is trusted for this.
- Remote callers get administrator commands only. A sign-in is bound to its origin: a remote sign-in can't be used locally or from another address, and a local one can't be used remotely.
- Every remote sign-in, sign-out, refusal and signed change records "remote over SSH from <address>". The Linux audit trail records the SSH sign-in independently: a cross-check like the 10:40 lockout.
- The Windows tool keeps one SSH session open while it runs, refuses unknown PC identities (`StrictHostKeyChecking=yes`), and the laptop's setup checks the PC's fingerprint against the one the PC printed before trusting it.
- Trade-off recorded: the laptop's key has no passphrase, so the tool can start without one. Anyone with that file could reach the relay, but could still do nothing without the administrator's password, and only from the home network.

**Development test (build environment):** `test/dev_test_remote.py`, 19 of 19: origin decided correctly (relay under sshd is remote with the laptop's address; the local tool, a relay not started by sshd, and SSH_CONNECTION alone are all local); remote game starts, checkouts and requests refused and recorded with the origin; sign-ins bound to their origin both ways; the relay passes requests through unchanged and survives a bad line. Not tested here: the Windows tool itself (no Windows in the build environment) and the SSH server; both are checked on the real machines.

## A14. Deployment on pop-os and the Windows laptop (6 December 2026, 13:40 to 14:23 ET; version 0.3.0)

**Setup fixes found during deployment (each recorded as found):**
1. `remote-setup.sh` looked for the settings at `/etc/game-access/game-access.conf`; they are at `/etc/game-access.conf`. Stopped at its first check; nothing changed. Fixed.
2. The SSH configuration test needs `/run/sshd`, which exists only after the SSH service first starts. Stopped after installing the server and writing the restrictive settings, before adding any key. Fixed: the folder is created first.
3. The "no root sign-in" check asked for the per-user view, which doesn't show that setting; the PC was correct (`permitrootlogin no`, set only by this project's file). Fixed: the check reads the plain effective settings.
4. `setup-laptop.ps1`: Windows PowerShell 5.1 treats `ssh-keyscan`'s note on its error channel as an error. Fixed; then `ssh-keyscan` for Windows (OpenSSH_for_Windows 9.5p2) could not agree a key exchange with the PC's OpenSSH 9.6p1 ("unsupported KEX method sntrup761x25519"). The laptop setup now checks the PC with `ssh` itself, saving the host key to a temporary file and trusting it only after the fingerprint is confirmed; this also proves the laptop's key is accepted.

**PC (remote-setup.sh):** 11 checks; 10 passed on the first full run, the root check failing for reason 3; the PC at 192.168.0.103, home network 192.168.0.0/24, ufw on with SSH allowed from that network only; host key `SHA256:Rr1Gje1wemKziQsVwzaLzTdpX3YsO68Txw73nAX53pk`.

**Laptop:** fingerprint compared and confirmed by the user; setup passed (screenshot taken).

**First remote session (user, 14:20 to 14:23 ET):** worked without fault, with screenshots. From the access trail as seen on the laptop (screenshot 14:34):

| Event | Time | Recorded |
| --- | --- | --- |
| POPOS1-GAC-01-000000000069 | 14:20:08 | trailadmin: admin signed in; "tool run in the session of trailadmin; remote over SSH from 192.168.0.100" |
| POPOS1-GAC-01-000000000070 | 14:22:09 | trailadmin: access revoked, tplayer, signed by trailadmin; "access status no access -> revoked; made remote over SSH from 192.168.0.100" |
| POPOS1-GAC-01-000000000071 | 14:23:16 | trailadmin: trail verified; "70 events checked; chain, sequence and anchors intact" |

The three runs of remote-setup.sh (13:58, 13:59, 14:01) appear as service stopped and started, 0.3.0, each with the save slots relocked.

**Finding (for 0.3.1):** the remote verification (…0071) doesn't say it was remote; only sign-in, sign-out, refusals and signed changes carry the origin. The sign-in it followed does, so the session is traceable, but every remote event should say so.

**Finding, for the Audit Trail Viewer:** this PC's address is 192.168.0.103, the address set as the 3D printer in the viewer's settings. That most likely explains the open item where port-0 connections by wine, sudo and Steam were labelled "3d-printer": they were this computer, not the printer. To fix in the viewer's settings (printer's real address) and recheck.

## A15. Build 0.3.1 (6 December 2026, 14:45 ET)

From A14 and the earlier review-report finding (12:49 report: "Events: 58" but "Integrity: PASSED - 57 events"):
- Every record written for a remote caller now carries "remote over SSH from <address>": trail verification, wrong passwords, lockouts, separation-of-duties refusals and failed changes, in addition to sign-in, sign-out and signed changes (0.3.0).
- The review report's integrity line states when the check was run ("checked at 12:48:44: PASSED - 57 events ..."), on the PC and on the laptop, so a later event, such as the record of the check itself, isn't read as unverified.
- Development test: `test/dev_test_remote.py` 24 of 24 (5 new: remote wrong password, remote lockout, local wrong password unchanged, remote verification).

## A16. Proposed, not built: a data owner role (user, 6 December 2026, 15:18 ET; named 15:21)

The user proposes a third role group: **data owners**, the people responsible for the data files, who are neither operators (players) nor administrators. Only they would authorize an operator's access to protected data files (here, releasing a campaign save slot), remotely and with an electronic signature. Administrators would keep accounts and the system but no longer approve access to data; operators keep using the instrument and asking. This extends separation of duties from "no one approves their own access" to "the person responsible for the data decides; the people who run or administer the system don't". (Named in steps: first written as "data reviewer", then "the operators' supervisor"; the user settled on "the person responsible for the data files", written as "data owner", at 15:21.) Shown on the project page and the deck's conclusion as "Proposed next"; to be designed before it's built.

## A17. Build 0.4.0: data owners (6 December 2026, from 15:27 ET)

**Decisions (user, 15:27 ET):** build the data owner role now rather than describe it as proposed, so the project's title ("... with Data Owner User Group") is true; data owners decide on **data files only** (erase or overwrite of a protected save), while administrators keep deciding who may use the application.

**Design:**
- New group `data-owners` (setting `OWNERS_GROUP`), created by the installer and watched for changes made outside the tool, like the other two.
- Data-file decisions (release, or rejection of an erase request) need a signer in `data-owners` and not in `trail-admins`; every other change needs an administrator. Refusals are recorded with the reason.
- No one decides on their own request (unchanged; wording now covers both roles).
- Data owners sign in to the same tools (PC and Windows); sign-ins record the role. Signatures carry their own meaning ("Approved by the data owner: ...", "Rejected by the data owner: ...") and "signed as data owner" or "signed as administrator".
- Remote: `remote-setup.sh --account NAME` installs a laptop key for a data owner too; SSH allows administrators and data owners only.

**Development tests:** `test/dev_test_owners.py` 17 of 17 (administrator refused on data files and recorded; data owner releases and rejects, recorded with the data owner's meaning; data owner refused on application access and accounts; own request refused; someone in both groups refused; remote release recorded as remote). `test/dev_test_remote.py` 24 of 24. `test/dev_test_slots.py` updated: an administrator's release is refused and the data owner's is applied (test machine only).

**A16 is now built** (it was recorded as proposed at 15:18).

## A18. Data owners on the real machine (6 December 2026, 15:32 to 15:40 ET; version 0.4.0)

Installed with `install.sh --admin trailadmin` (service 0.4.0 started at 15:32:51; `data-owners` noted with no members), test data owner `towner` added outside the tool (recorded at 15:33:11 as "role group changed outside the access tool: added towner"). Then, from the access trail:

| Event | Time | Recorded |
| --- | --- | --- |
| …0090 | 15:36:37 | vacation: erase or overwrite of campaign slot 02 requested (pending) |
| …0091 | 15:37:41 | trailadmin signed in "as administrator" |
| …0092 | 15:38:04 | trailadmin: **release refused**, "separation of duties: an administrator may not decide on access to data files" |
| …0094 | 15:38:53 | towner signed in "as data owner" |
| …0095 | 15:39:35 | towner: **campaign slot released for erase or overwrite**, slot 02 (vacation), signed by towner; "slot 02 unlocked until the game next closes; signed as data owner" |
| …0096 | 15:40:06 | towner: trail verified, 95 events, chain, sequence and anchors intact |

Screenshots 22 and 23 in the gallery.

**Finding (for 0.4.1):** the signature dialog showed the administrator the data owner's meaning ("Approved by the data owner: ...") and asked for a reason and password before the service refused. The refusal is correct and recorded, but the tool should say before signing that only a data owner may decide, and not offer the data owner's meaning to anyone else.

## A19. Build 0.5.0: captain's orders at the gate (7 December 2026, governance stage 4)

From the governance design plan (draft 3, `../governance/design-plan.md`), which was tentatively approved: the game won't start while a captain's order waits for acknowledgment.

- **Only the gate changed.** Before starting the game it asks the governance service (`launch_check`). The governance service, not this program, records a held start in the orders register.
- **The governance core is optional.** Without it (no `/etc/governance.conf`) the gate behaves as before. If it is installed but unreachable, the game doesn't start, the same fail-closed rule as the access service.
- **The panel opens with the game.** After an allowed start, the gate opens the Starfleet Command panel (`starfleet-panel`) beside the game, then starts the game as before.
- **Tests:** the hold logic was tested against a running governance service (no governance; installed with nothing waiting; installed but unreachable). The hold and acknowledgment end to end are tested by hand on the PC with the panel.

