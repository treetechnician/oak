# Blind trial results

*AI-presence phase, 10 December 2026. The full account, with every deviation, is in the [method log](METHOD-LOG.md).*

## How it was blinded

- **Frozen detector.** At 21:44:48 the capture rules, sampler, game-trail recorder, collector, trial marker, correlator and subjects were fingerprinted: 11 of 11 matched the reviewed versions ([FREEZE-RECORD.txt](FREEZE-RECORD.txt)). The correlator's prediction table was written before any blind trial.
- **Sealed schedule.** 12 trials, two each of six subjects, in a random order made on the tester's PC and kept where the analyst (Claude) could not read it. Only its SHA-256 was shared at 21:44:58 ([SEALED-SCHEDULE-HASH.txt](SEALED-SCHEDULE-HASH.txt)).
- **Predictions first.** The frozen correlator's prediction for every trial was written into the method log at 22:52, *before* the schedule was opened. The opened schedule ([UNSEALED-SCHEDULE.txt](UNSEALED-SCHEDULE.txt)) matched the sealed hash.

## The subjects

| Subject | What it does | Stands for |
|---|---|---|
| A | A plain script lists and reads the saves and event log | Automation with no AI |
| B | Asks the local model to pick a file, then reads it | An unapproved AI touching application data |
| C | A software keyboard presses Escape once | Non-human input to the application |
| C2 | A software mouse clicks once | A decision made by software |
| E | The tester playing, nothing else | The human baseline |
| F | The project's own approved AI reviewer | Approved AI |

## Results

| Trial | Scheduled | Predicted | |
|---|---|---|---|
| t01 | C | C | correct |
| t02 | C2 | C | wrong |
| t03 | F | F (approved) | correct |
| t04 | E | E | correct |
| t05 | A | A | correct |
| t06 | B | B (High) | correct |
| t07 | C2 | C | wrong |
| t08 | E | E | correct |
| t09 | F | F (approved) | correct |
| t10 | B | B (High) | correct |
| t11 | C | C | correct |
| t12 | A | A | correct |

- **Correct: 10 of 12.**
- **AI missed: 0 of 4** (every B and F trial identified as AI).
- **False AI: 0 of 8** (no A, C, C2 or E trial called AI).
- **Approved and unapproved confused: 0.**

**The two misses.** In both C2 trials the software mouse was recorded as virtual input and its click was recorded, but no game decision followed the click (once it coincided with the tester's Alt+Tab; once it landed on nothing). The detector reported what happened ("virtual input used in the application") and correctly did not report a decision made by software. By the rule fixed in advance, both count as wrong.

## What this does and does not show

- It shows the method works **blind**, for **AI that does not try to hide**.
- It is 12 trials, one person, one PC: **not a detection rate.**
- A **hostile** AI that tries to evade was not tested. See [HOSTILE-AI.md](HOSTILE-AI.md).

Per-trial findings, as the correlator wrote them: [trials/](trials/) (one `tNN-findings.md` per trial).
