# Game Access Control 0.5.0

Part 11-style user access control for starting **Star Trek: Voyager - Across the Unknown** on the home Pop!_OS PC, with a readable, tamper-evident access trail and an administrator tool for changing local user access. Home prototype, to demonstrate "what could be"; not for the qualified work instrument.

The first program built on the project's **Event ID Standard 1.0** (`../standards/`): every event has an ID like `POPOS1-GAC-01-000000000012`, numbered without gaps, chained by SHA-256 fingerprints, and anchored.

## Roles

| Role | Linux group | May |
| --- | --- | --- |
| Player (operator) | `stv-players` | start the game (after entering their own password); ask for access, and ask to erase or overwrite a protected save |
| Administrator | `trail-admins` | grant, suspend, restore and revoke access to the application; approve or reject access requests; clear lockouts; read, verify, export and report the trail |
| **Data owner** (0.4.0) | `data-owners` | the person responsible for the data files: **the only role that may approve or reject access to protected data files** (erase or overwrite of a campaign save); read, verify, export and report the trail |

Each role is a **separate account**. Separation of duties: no one decides on their own request; administrators may not decide on access to data files; anyone in both the administrator and data owner groups may decide on neither. Every decision is an electronic signature that records which role it was signed as.

## What happens

**Starting the game.** Steam runs `gac-gate` before the game. It asks for the player's **own password, every time**. The access service (root) checks the password, the account's access and any lockout, and records the attempt. The game starts only if the answer is "allowed"; if the service isn't running, the game doesn't start.

**No access?** The gate offers **Request access**, with a reason. The request gets an ID (e.g. `REQ-20261206-001`) and waits for an administrator.

**Administrator changes.** In **Game Access Control (admin)** the administrator signs in, then grants, suspends, restores or revokes access, approves or rejects requests, or clears a lockout. **Every change needs a reason and the administrator's password**: an electronic signature recorded with the signer's account and full name, the date and time, and its meaning (e.g. "Approved: grant access to the game"). The service applies the change (group membership) and records it, linked to the request it answers.

**Lockout.** 5 wrong passwords within 15 minutes lock the account for the game (and the admin tool) for 15 minutes. An administrator can clear it with a signed change. This lockout applies to the game only; signing in to the computer isn't affected.

**Detective and preventive controls.**
- A game start that **didn't pass the gate** (for example, the launch option removed) is recorded and **stopped** (`ENFORCE="stop"`; set `"record"` to record only).
- **Changes to the two role groups made outside the tool** (e.g. by root with `usermod`) are recorded as warnings.
- The service records when it starts and stops, so a gap in service is visible.

## Save protection (0.2.0)

Game saves stand in for GMP data: nothing is erased or overwritten without approval.

- **Campaign save slots (00, 01, 02) are locked** with Linux's immutable flag whenever they aren't in use. Nothing can change or delete their files, not even the player's own account or the game. Q Trials slots (03, 04, 05) and the shared index file are never locked.
- **At the gate**, after the password, the player chooses the campaign slot to play (or none, for Q Trials or a new campaign in an empty slot). Only that slot is unlocked, and all campaign slots are locked again when the game closes, or after 3 minutes if the game never starts.
- **To erase or overwrite another campaign slot** (the game's delete button, or a new campaign over an old one), the player chooses it and presses **Request erase/overwrite of slot**, with a reason. The slot stays locked until a data owner approves the request with a signature (since 0.4.0; administrators are refused); it is then released until the game next closes.
- **A new campaign in an empty slot** may be started without a checkout. If it's erased before the game closes, that is allowed (the data was never kept) and recorded as "campaign created and erased in the same session"; if it's kept, it's recorded and locked when the game closes.
- **Choosing no slot** warns that progress in an existing campaign won't be saved (its saves are locked), and asks for a second press.
- **Limit:** erasing the slot that is checked out for play can't be told apart from normal saving while it happens. It is detected when the game closes (its older sector saves are gone) and recorded as a warning. The game trail's save versioning keeps every earlier version either way.
- Root can still remove the flag; that use of root shows in the main audit trail.

## What is recorded

Every event: campaign slots locked, checked out, released and relocked; erase requests and their approvals; a checked-out slot erased without approval; game start allowed, refused (wrong password, no access, suspended, revoked, locked out) or cancelled; game started and closed; access requested; administrator signed in, signed out or refused; every signed change; refused changes (wrong signature, separation of duties); lockouts; role-group changes outside the tool; trail verifications; service start and stop.

## The readable archive

`/var/log/game-access/access-trail.csv`: plain CSV, readable by administrators only (root:trail-admins, 0640), written only by the service, never edited. Each row has the Event ID Standard's core fields (`event_id`, `time_utc`, `utc_offset`, `person`, `action`, `object`, `result`, `source_ref`, `prev_hash`, `hash`) followed by `time_local`, `full_name`, `request_id`, `reason`, `signer`, `signer_name`, `meaning`, `detail`.

In the admin tool, **Access trail**:
- **Show**: everything, game starts, requests and decisions, signed changes, refused/failed/locked/warnings, administrator sign-ins; plus a text filter;
- **Verify trail**: recomputes every fingerprint and checks the chain, the sequence and the anchors;
- **Export CSV** of the filtered view;
- **Save review report**: plain text that prints on US Letter in black and white, with the integrity result and lines for the reviewer's name, date and signature.

From a terminal: `sudo gac-daemon --verify`.

**Anchors:** after every event the newest event ID and fingerprint are added to `/var/log/game-access/anchors.txt` and to a copy in the administrator's `~/game-access-anchors/`. Removing events from the end of the trail is then detectable.

## Remote administration from a Windows laptop (0.3.0)

The administrator can work from a Windows laptop on the same home network, with the same sign-in, electronic signatures, separation of duties and lockout as at the PC.

**How it stays closed.** The access service still listens only on its local socket; nothing new faces the network except the SSH server, which is limited to:
- the administrator account only (`AllowUsers trailadmin@<home network>`), from the home network only;
- key sign-in only (no passwords over SSH), no root, no forwarding of any kind;
- the laptop's key can run one program, `gac-relay`, which passes requests to the local socket and does nothing else.

The access service decides for itself whether a caller is remote (the relay's process, started by sshd, and its SSH connection), never from anything the caller sends. Remote callers get administrator commands only; starting the game, checkouts and requests stay at the PC. A sign-in is valid only from where it was made. Every remote sign-in and signed change is recorded with **"remote over SSH from <laptop address>"**, and the Linux audit trail separately records the SSH sign-in.

**Set up**
1. **Laptop:** run `powershell -ExecutionPolicy Bypass -File windows-remote\setup-laptop.ps1`. It makes the laptop's key and puts `gac-admin-laptop-key.pub` on the Desktop.
2. **PC:** copy that `.pub` file into this folder, then `sudo bash remote-setup.sh --key gac-admin-laptop-key.pub`. It updates the service to 0.3.0, sets up SSH, runs 11 checks, and prints the PC's address and SSH fingerprint.
3. **Laptop:** run `setup-laptop.ps1 -PcAddress <address>`, compare the fingerprint with the PC's, answer `yes`. It makes a Desktop shortcut, **Game Access Control (remote)**.

To turn it off: `sudo bash remote-setup.sh --remove` (SSH server off, laptop key and relay removed).

## Install

1. **Create the administrator account** (a separate person-account, e.g. `trailadmin`), and for testing a **test player** (e.g. `tplayer`):
   ```bash
   sudo adduser trailadmin
   sudo adduser tplayer
   ```
2. **Install**, naming the administrator:
   ```bash
   cd "/mnt/babyyoda/Projects/Audit Trail/game-access"
   sudo bash install.sh --admin trailadmin
   ```
   It ends with PASS/FAIL checks and records this trail's genesis in `../standards/event-id-registry.csv`. To update an existing install, close the game and run the same command again.
3. **Steam:** game **Properties > Launch Options**:
   ```
   WINEDLLOVERRIDES="dwmapi=n,b" gac-gate %command%
   ```
   From now on a game start that doesn't pass the gate is stopped.

No one is a player after install, including you. Your first start is refused with "no access"; request access, and approve it as the administrator. That first grant is then signed and recorded like every other.

## Files

| File | Installed to | What it is |
| --- | --- | --- |
| `gac-daemon` | `/usr/local/sbin/` | Access service (root): password checks, decisions, the only writer of the trail, watchers |
| `gac-gate` | `/usr/local/bin/` | Launch gate (Steam launch option) |
| `gac-admin` | `/usr/local/bin/` | Administrator tool |
| `game-access.service` | `/etc/systemd/system/` | Starts the service at boot |
| `game-access.conf` | `/etc/game-access.conf` | Roles, folders, lockout, enforcement |
| `game-access.pam` | `/etc/pam.d/game-access` | System password check (pam_unix only) |
| `game-access-admin.desktop` | `/usr/share/applications/` | App menu entry |
| `gac-relay` | `/usr/local/bin/` | Remote relay (0.3.0): run by SSH for the laptop's key only |
| `remote-setup.sh` | | Set up, check or remove remote administration (0.3.0) |
| `windows-remote/setup-laptop.ps1`, `windows-remote/GameAccessRemote.ps1` | the laptop | Laptop setup, and the Windows administrator tool |
| `install.sh`, `uninstall.sh` | | Install and remove (the trail is always kept) |
| `test/dev_test.py`, `test/dev_test_slots.py` | not installed | Development tests (32 and 26 checks); they change accounts, groups and file attributes, so only for a test machine |
| `test/dev_test_remote.py` | not installed | Development test of remote origin, remote limits and the relay (24 checks); needs no root |
| `test/dev_test_owners.py` | not installed | Development test of the data owner role (17 checks); needs no root |
| `DECISIONS.md` | | Requirements, decisions and test records |

## Notes

- With the Game Input Trail running, the password typed at the gate is never revealed: the input recorder counts letter and number keys without naming them.
- Python standard library only (plus Tk for the two windows). The password check uses the system's PAM through `ctypes`.

## Version history

- **0.5.0** (7 December 2026): **captain's orders at the gate.** Where the governance core is installed (`../governance/`), the gate asks it before every game start. While an approved captain's order waits for acknowledgment, the start is held, the governance register records the hold, and the Starfleet Command panel opens. Every allowed start opens the panel beside the game. If the governance service is installed but unreachable, the game doesn't start (fails closed). Only the gate changed; the access service stays 0.4.0.

- **0.4.0** (6 December 2026): **data owners**. A third role group, `data-owners`, the people responsible for the data files, alone approve or reject access to protected data files; administrators keep application access and accounts but may not decide on data access. Data owners sign in to the same admin tool, at the PC or remotely from the laptop (`remote-setup.sh --account`). The installer creates the group; the access service records which role every signature was made as. Development tests: data owner rules 17 checks; remote 24; slot test updated so the release is signed by a data owner.

- **0.3.1** (6 December 2026): every event made remotely says so, including trail verification, wrong passwords and lockouts, refusals and failed changes (finding from the first remote session, DECISIONS A14). The printable review report states when the integrity check was run, so events written after it (such as the record of the check itself) aren't mistaken for unverified ones. Development test of remote administration: 24 checks.

- **0.3.0** (6 December 2026): remote administration from a Windows laptop over SSH. The service recognizes remote callers itself, allows them administrator commands only, binds a sign-in to its origin, and records "remote over SSH from <address>" with every remote sign-in and signed change. New: `gac-relay`, `remote-setup.sh`, the Windows tool. The trail format is unchanged. Deployed the same day; four setup fixes found during deployment are recorded in DECISIONS A14, including checking the PC with `ssh` rather than `ssh-keyscan`, which for Windows 9.5 can't agree a key exchange with OpenSSH 9.6.

- **0.2.1** (6 December 2026): from the real-game challenge test. A new campaign created and erased in the same session without a checkout is allowed and recorded (user's option B); a new campaign kept in an empty slot is recorded. The gate warns that choosing no slot means existing-campaign progress won't be saved.
- **0.2.0** (6 December 2026): save protection. Campaign save slots locked unless checked out at the gate or released by a signed approval of an erase request; Q Trials never locked; erasure of a checked-out slot detected; slot states shown in the gate and the admin tool. The installer adds the new settings to an existing configuration and refuses to run while the game is running.
- **0.1.0** (6 December 2026): first version. Launch gate with password at every start; group-based roles; access requests; signed administrator changes with reason and meaning; separation of duties; lockout; ungated starts stopped; role-group changes outside the tool recorded; trail per the Event ID Standard with hash chain, anchors and verification; admin tool with export and printable review report.
