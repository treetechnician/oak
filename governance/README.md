# Governance core G0.4.0 (stages 2 to 4, and the review loop with ALL STOP)

The Linux side of real-time change control: the **orders register** for Starfleet orders, the **electronic signatures** that make them, and the `gov` command-line tool. The Windows Governance Console (stage 3) and the Starfleet Command panel (stage 4) will talk to the same service. Design: [design-plan.md](design-plan.md).

| Role | Group | May |
| --- | --- | --- |
| Data Owner | `data-owners` | request an order, or its rescission |
| Quality (Starfleet Command) | `quality` | approve or reject a request |
| Captain | `stv-players` | acknowledge an approved order; it applies from then |
| System Administrator | `trail-admins` | read the register; may not request or decide |

Rules the service enforces:

- **Two-part signature:** every signature takes the signer's account name and system password, checked against PAM and the signer's role.
- **No self-approval:** no one decides on their own request.
- **No one in two roles:** anyone in both `data-owners` and `quality` may neither request nor decide.
- **Wrong passwords count:** five wrong passwords in 15 minutes lock the signer out for 15 minutes.
- **Everything is recorded:** every refusal goes into the register.
- **Rescinding takes both signatures,** like a new order.

## Install

1. Create the Quality test account (a separate person from your Data Owner and administrator accounts):
   ```
   sudo adduser tquality
   ```
2. From this folder:
   ```
   sudo bash install.sh --quality tquality
   ```
   The installer adds the account to `quality`, installs the service and tool, records the register's genesis in the Event ID registry, and runs its checks.

## Use

```
gov orders                    list Starfleet orders and their state
gov request                   Data Owner: request a new order
gov approve CC-2026-001       Quality: approve (gov reject to reject)
gov ack CC-2026-001           Captain: acknowledge
gov rescind CC-2026-001       Data Owner: request a rescission
gov register 20               the last 20 register records (Data Owner, Quality, administrator)
gov verify                    check the hash chain, sequence and anchors
```

## Windows Governance Console (stage 3)

The console runs on the Windows laptop and talks to this service over SSH.
- **Lab systems:** you choose a lab system; Star Trek: Voyager - Across the Unknown opens the **Star Trek Command** module.
- **Accounts:** you work as one account at a time, a Data Owner or Quality.
- **Signing:** each signature still takes that account's password, checked on the PC.

Over SSH, the service enforces three rules:
- **Sign as the account you connected as:** two factors, the laptop's key and the password.
- **No acknowledgments over SSH:** the captain acknowledges at the game.
- **Every step is recorded with the laptop's address.**

Setup, in order:

1. **On the laptop:** `powershell -ExecutionPolicy Bypass -File windows\setup-laptop.ps1` puts `governance-laptop-key.pub` on the Desktop. Copy that file to the PC (it's the public half, safe to copy).
2. **On the PC:** `sudo bash remote-setup.sh --key governance-laptop-key.pub` turns on the SSH server. It's limited to the home network, the Data Owner and Quality accounts, and key sign-in, and the key can run only `gov-relay`. Note the address and fingerprint it prints.
3. **On the laptop:** `powershell -ExecutionPolicy Bypass -File windows\setup-laptop.ps1 -PcAddress <address>`. Check the fingerprint matches, and it makes the **Governance Console** shortcut.

Safety: this opens a door for prototyping. `sudo bash remote-setup.sh --remove` closes it again.

## Starfleet Command panel (stage 4)

A small window beside the game, `starfleet-panel`. It shows new Starfleet orders waiting for acknowledgment and the orders in force.
- **A new order** brings the panel to the front with a desktop notification: "Captain, Starfleet Command orders: …".
- **To acknowledge,** the captain presses **Acknowledge...** and enters their own password. The order applies from that moment.
- **Game starts are held** while an order waits (Game Access Control 0.5.0), and the hold is recorded. Every allowed start opens the panel.
- **Ignoring the panel becomes a finding.** An order that arrives during play and goes unacknowledged for 10 minutes of play is recorded as a finding (proposed severity Minor).

### Status lights (G0.5.0)

Each order on the panel has a light. The light always comes with a symbol and a word, so it reads without color too: for color-blind viewers, and on a black-and-white printout.

| Light | Symbol and word | Meaning |
|---|---|---|
| Red, flashing | ■■ ALL STOP | This order stopped the ship. |
| Red | ■ BROKEN | Broken this game session; the severity waits for Quality. |
| Amber | ▲ ACK NEEDED | Approved; the captain hasn't acknowledged it. |
| Amber | ▲ CHECKING | Decisions are waiting for the AI review. |
| Amber | ▲ NOT CHECKED | The review loop has gone quiet (no heartbeat for 30 s during play) or one review has run over 5 minutes. |
| Green | ● OK | Acknowledged, and every decision reviewed so far complies. |
| Grey | ○ NOT CHECKABLE | The game trail can't see this choice ("Abandon.", "Leave for now."). |

**Green means "checked", never just "no news".** While decisions wait for review the light stays amber, and a silent loop turns it amber too. The most urgent lights sort to the top. The review loop sends the service a heartbeat every 10 s with the number of decisions waiting.

### Trail warning before signing (G0.5.1)

When an order names an option (a Prohibition or a Required choice), the governance service checks it against the game trail before anyone signs. If the trail has never recorded that option being chosen, or has never seen it at all, the Data Owner and Quality see a warning first. If they sign anyway, the warning is recorded with the signature. This stops an order nobody can check from being approved without anyone noticing.

## The review loop and ALL STOP (G0.4.0)

`gov-loop` (root service) runs the loop of the design plan through the existing audit trail system.

1. **Game Input Trail records each decision.**
2. **The loop exports a window.** As soon as a decision appears, it exports a window of up to 4 unreviewed decisions.
3. **The summarizer reviews it.** The existing AI Review Summarizer reviews the window on the processor, about 36 s during play.
4. **The reconciler checks the review.** It uses the review only if:
   - the summarizer's own check passed;
   - the input is the same (matching fingerprint);
   - every decision has a statement of its own;
   - each chosen option is quoted as recorded.
5. **The reconciler checks the decisions.** It compares each decision with the orders in force and records each break, with a proposed severity, for Quality to confirm.

An order can be marked **ALL STOP on a breach**. When the reconciler finds such an order broken, the service:
- freezes the game in place (nothing lost);
- shows ALL STOP on the panel, with a notification;
- records the loop's reaction time, from the decision to the stop.

Only Quality may release it, with a signature: `gov release`, or **Release ALL STOP...** in the console. The game then continues exactly where it was.

Reviews and their window exports are kept in `/var/lib/governance/reviews`. Tests: `python3 test/test_loop.py` (20 checks, with a stand-in model).

## Files

| File | Installed as | What |
| --- | --- | --- |
| `gov-daemon` | `/usr/local/sbin/gov-daemon` | The service, the only writer of the register |
| `gov` | `/usr/local/bin/gov` | The command-line tool |
| `starfleet-panel` | `/usr/local/bin/starfleet-panel` | The Starfleet Command panel (stage 4) |
| `gov-loop` | `/usr/local/sbin/gov-loop` | The review loop: AI review, reconciler, ALL STOP |
| `gov-relay` | `/usr/local/bin/gov-relay` | Passes the console's requests from SSH to the service (stage 3) |
| `remote-setup.sh` | - | Turns the console's SSH link on, or off with `--remove` |
| `windows/` | laptop | `setup-laptop.ps1` and `GovernanceConsole.ps1` |
| `governance.conf` | `/etc/governance.conf` | Lab systems, role groups, lockout, Event ID source POPOS1-GOV-01 |
| `governance.pam` | `/etc/pam.d/governance` | Password check (system password only) |
| `governance.service` | `/etc/systemd/system/` | Starts the service at boot |

Register: `/var/log/governance/orders-register.csv` (root and administrators only), with `anchors.txt` there and a daily anchor copy in the Quality account's `governance-anchors` folder.

## Tests

`python3 test/test_core.py` runs the stage 2 challenge tests without root and without touching accounts. It uses stand-in groups and passwords, and covers:
- the wrong group refused;
- self-approval refused;
- wrong passwords counted, then lockout;
- rescission;
- signature records;
- tampering (an edited record, a deleted record) detected.

The same checks are then repeated by hand on the installed system with real accounts; see DECISIONS.md.

`sudo bash uninstall.sh` removes the programs and keeps the register, state, anchors, groups and accounts.

*Home prototype: a video game stands in for a lab system, and Starfleet orders for approved changes. Nothing touches the work instrument.*
