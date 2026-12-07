# Governance core G0.1.0 (stage 2)

The Linux side of real-time change control: the **orders register** for captain's orders, the **electronic signatures** that make them, and the `gov` command-line tool. The Windows Governance Console (stage 3) and the Starfleet Command panel (stage 4) will talk to the same service. Design: [design-plan.md](design-plan.md).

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
gov orders                    list captain's orders and their state
gov request                   Data Owner: request a new order
gov approve CC-2026-001       Quality: approve (gov reject to reject)
gov ack CC-2026-001           Captain: acknowledge
gov rescind CC-2026-001       Data Owner: request a rescission
gov register 20               the last 20 register records (Data Owner, Quality, administrator)
gov verify                    check the hash chain, sequence and anchors
```

## Files

| File | Installed as | What |
| --- | --- | --- |
| `gov-daemon` | `/usr/local/sbin/gov-daemon` | The service, the only writer of the register |
| `gov` | `/usr/local/bin/gov` | The command-line tool |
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

*Home prototype: a video game stands in for a lab system, and captain's orders for approved changes. Nothing touches the work instrument.*
