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
