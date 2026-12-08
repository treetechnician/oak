# Governance core: decision log

## G0.1.0, 7 December 2026 (stage 2)

**Built from draft 3 of the design plan, after stage 1** (see stage1-report.pdf in the project folder).

- **One service writes the register.** It follows Game Access Control's pattern: a root service on a local socket, PAM for passwords, the Event ID Standard 1.0 (source POPOS1-GOV-01), a SHA-256 hash chain and anchors. Code is copied, not shared, so each program stays discrete and qualifiable on its own.
- **Signatures name the signer.** Each signature carries an account name and a password. Its role comes from the signer's group, not from the desktop account that typed it. The desktop account is recorded with every action.
- **Separation of duties, as approved in the design:**
  - Data Owners request.
  - Quality decides.
  - The captain acknowledges.
  - System Administrators may not request or decide.
  - Anyone in both data-owners and quality may do neither.
  - No one decides on their own request. This is checked even if the requester later moves to Quality.
- **Rescission takes both signatures.** The order stays in force until Quality approves its rescission.
- **The register file is readable by root and administrators only.** Data Owners and Quality read it through the service (`gov register`).
- **Orders with an end date end on their own,** and the end is recorded.
- **Deferred to stage 4:** the 10-minute unacknowledged-order finding and the launch hold, which belong with the panel and Game Access Control.

### Challenge tests

Automated, `python3 test/test_core.py`, 31 checks, all passed 7 December 2026:
- wrong group refused (Quality requesting, an administrator requesting or approving, someone in both roles);
- self-approval refused;
- a wrong password counted, then lockout after the limit;
- missing reasons, bad parameters, past end dates and unknown lab systems refused;
- rescission takes both signatures;
- every refusal recorded;
- every signature record carries printed name, time and meaning;
- no password stored;
- an edited record and a deleted record both detected by verification.

By hand on the installed system (POPOS1), with real accounts and passwords, 7 December 2026:

- **Installed G0.1.0.** All 9 installer checks passed. Genesis `GENESIS POPOS1-GOV-01 2026-12-07T23:44:14.184Z` was added to the Event ID registry. The automated tests were re-run on the PC: 31 of 31 passed.
- **First order, end to end.** CC-2026-001 (Limit: no away mission below 60% success chance, High) was:
  - requested by towner (event 007);
  - approved by tquality (009);
  - acknowledged by the captain at 18:52:39 EST (011).
- **Wrong group: refused.** tquality tried to request an order (008).
- **Self-approval: refused.** towner tried to approve their own request, CC-2026-002 (014). The refusal came from the role check ("only Quality may approve"), which stops a requester before the own-request rule is reached. That rule itself is covered by the automated test where the requester later moves to Quality. Quality then rejected CC-2026-002 (015), so it never went into force.
- **Wrong passwords: counted.** Two wrong signature passwords were recorded (010, 012), each with the count shown.
- **Tampering: detected, on a copy of the register** (the live one was not touched):
  - an edited reason on the approval broke event 009's fingerprint;
  - deleting the two refusals gave 6 findings (sequence gaps, a broken chain, anchors listing missing events);
  - the restored copy verified intact.
- **The register verifies intact:** 15 events.

Stage 2 closed 7 December 2026.

## G0.2.0, 7 December 2026 (stage 3: the Windows Governance Console)

- **One account per connection.** The console connects over SSH as one account at a time (a Data Owner or Quality), using the laptop's key. That key can run only `gov-relay`, which passes requests to the service.
- **Two factors over SSH.** The service recognizes remote callers itself, from the relay process and its SSH connection, never from anything the caller sends. Over SSH a signer must sign as the account they connected as: two factors, the laptop's key and the password.
- **No acknowledgments over SSH.** The captain acknowledges at the game.
- **Every remote step records the laptop's address.**
- **`remote-setup.sh` opens the link; `--remove` closes it.** The SSH server is limited to the Data Owner and Quality accounts, the home network (192.168.0.0/24, also enforced by ufw) and key sign-in only. It allows no root sign-in and no forwarding of any kind.
- **A false failure in the setup checks was found and fixed.** The first run reported "no root sign-in" as failed while the setting was `no`. Strict pipe handling counted grep's early stop as a failure. The checks now run without it, and the re-run passed 12 of 12.

### Challenge tests, by hand, 7 December 2026

- **Laptop setup:** the PC's fingerprint matched (`SHA256:Rr1Gje1wemKziQsVwzaLzTdpX3YsO68Txw73nAX53pk`), and the laptop's key was accepted.
- **CC-2026-003** (Prohibition: no combat unless ambushed, Medium):
  - requested by towner from the console (event 020);
  - approved by tquality from the console (021);
  - both marked "remote over SSH from 192.168.0.102";
  - acknowledged by the captain on the PC (022).
- **A second command through the key was refused.** `ssh ... towner@192.168.0.103 whoami` didn't run `whoami`. The relay ran instead and rejected non-JSON input.
- **Automated tests:** 37 of 37 passed, including signing as a different account than the one connected (refused) and acknowledgment over SSH (refused).
- **The register verifies intact:** 22 events.

## G0.2.1, 7 December 2026

- **Clearer wording for remote records.** They now read "connected as <account>, remote over SSH from <address>" instead of "entered by desktop account <account>". Over SSH the account is the one the laptop connected as, not a desktop. No other change; tests 37 of 37.

Stage 3 closed 7 December 2026.

## G0.3.0, 7 December 2026 (stage 4: the Starfleet Command panel)

- **The panel shows the captain's orders and takes the acknowledgment.** `starfleet-panel` is a small window beside the game. It shows new orders waiting for acknowledgment and the orders in force. A new order brings it to the front with a desktop notification: "Captain, Starfleet Command orders: …". The captain acknowledges with their own password.
- **Game starts are held while an order waits.** Game Access Control's gate (0.5.0) asks the service before every start (`launch_check`), and the service records the hold. Every allowed start opens the panel.
- **Ignoring the panel during play becomes a finding.** An order that arrives during play and goes unacknowledged for 10 minutes of play is recorded once, as a finding with proposed severity Minor.

### Tests, 7 December 2026

- **Automated:** 43 of 43 passed:
  - the start is held while an order waits, and the hold is recorded;
  - the hold check isn't available over SSH;
  - no finding before 10 minutes of play;
  - after 10 minutes, the finding is recorded exactly once;
  - after acknowledgment, the game starts.
- **By hand, first run:** the captain acknowledged CC-2026-004 on the panel before starting the game (033). That's a real acknowledgment, kept on the record, so the test was run again with a new order.
- **By hand, second run:**
  - towner requested CC-2026-005 (no away mission below 80%) from the laptop (034), and tquality approved it (035);
  - the notification appeared, and the panel came to the front;
  - the next game start was held, naming CC-2026-005, and the panel opened (036);
  - the captain acknowledged on the panel (037);
  - the game then started.
- **The register verifies intact:** 37 events.
- **Finding: the panel does not stay above the game.** The window is set to stay on top, but on the COSMIC desktop the game covers it. This is the case the design plan allowed for. The fallback: run the game windowed, with the panel docked beside it; new orders still arrive as notifications.
- **Finding: the console offered the wrong role's buttons.** Working as Quality, the console still offered "Request an order", and tquality tried three times (027–029). All three were refused and recorded, but the console shouldn't offer them. Fixed in G0.3.1.

## G0.3.1, 7 December 2026

- **The service reports the caller's roles** with the order list.
- **The console greys out the other role's buttons.** Working as Quality, the Data Owner buttons are off, and the reverse. The service still checks every role itself; this only stops the console offering actions that would be refused. Tests 43 of 43.
