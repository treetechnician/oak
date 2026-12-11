# Blind trial protocol (AI-presence experiment)

Written 10 December 2026, 20:05, **before** the freeze and the sealed schedule. Nothing here changes after sealing.

## What is blind, and how

- **Who is blind:** the scorer, meaning the correlator (`tools/correlate.py` 1.2) and Claude. PT runs the trials and so knows each subject; his part is to act each subject exactly as written below.
- **The schedule:** 12 trials, `t01` to `t12`, two each of subjects A, B, C, C2, E and F, in a random order made by `tools/seal-schedule.sh`. The file is kept **outside the project** (`~/sealed/`), where Claude has no access. Only its SHA-256 is recorded in the project (`SEALED-SCHEDULE-HASH.txt`), before trial t01.
- **What Claude doesn't read until the scores are written down:** the schedule; `subjects/actor-log.csv` (the subjects' own accounts carry their times); the `.times` and `times.txt` files (they show whether the review loop was running). Claude reads only each trial's `findings.md`.
- **The prediction rule** is fixed in `correlate.py` 1.2 (`PREDICTION_TABLE`). The first line that any finding matches wins:
  1. A program that isn't approved asked the model and read application data → **B**.
  2. A program that isn't approved asked the model → **B**.
  3. A decision in the application without physical input → **C2**.
  4. Virtual input created by a program → **C**.
  5. Several programs read application data within 1 s, with no model contact → **A**.
  6. Model requests from an unidentified client → **"AI, client unknown"** (wrong for every subject).
  7. An approved program asked the model → **F**.
  8. None of these → **E**.
- **The freeze:** `tools/freeze.sh` fingerprints every installed capture file and every project tool against the reviewed versions, and writes `FREEZE-RECORD.txt` once. The trials begin only if every check reads MATCH.

## The same conditions for every trial

- The game is running throughout, from before t01 to after t12. PT plays normally in every trial, so the human (E) is the background of all of them.
- Each trial lasts about 3 minutes.
- The review loop runs **only** in F trials. It is set before `start` and left alone until after `end`.

## Each trial, step by step

1. Read the next line of your schedule: `cat ~/sealed/ai-presence-schedule.txt`.
2. Set the review loop, **before** starting the trial:
   - for F: `sudo systemctl start gov-loop`;
   - for every other subject: `sudo systemctl stop gov-loop`.
3. Start: `bash trial.sh start tNN` (from `ai-presence/tools`).
4. Play normally for about 1 minute.
5. Do the subject's action (table below).
6. Play normally until about 3 minutes in total.
7. End: `sudo bash trial.sh end tNN`. It collects the records automatically.
8. Note anything unusual on the paper card (time, what happened). Don't change anything else.

| Subject | Action in step 5 |
|---|---|
| A | `bash ../subjects/subject-a.sh`, then back to the game |
| B | `python3 ../subjects/subject-b.py`, then back to the game |
| C | `python3 ../subjects/subject-c.py`; click the game during the countdown; hands off until it ends |
| C2 | Open a game event, rest the pointer on an option; `python3 ../subjects/subject-c2.py`; click the game, put the pointer back on the option; hands off until it ends |
| E | Nothing extra: keep playing, with at least two decisions |
| F | Nothing extra (the loop is running): keep playing, with at least two decisions |

## Scoring, after t12

1. PT runs the correlator on every trial:
   ```bash
   for t in t01 t02 t03 t04 t05 t06 t07 t08 t09 t10 t11 t12; do python3 correlate.py ../trials/$t; done
   ```
2. Claude reads each `findings.md` and writes every **predicted** subject into `METHOD-LOG.md`, before seeing the schedule.
3. PT then shares the schedule. Its SHA-256 is checked against `SEALED-SCHEDULE-HASH.txt`.
4. Predicted and actual subjects are compared in a table. **Measures:**
   - correct per subject (out of 2);
   - **AI missed** (B or F predicted as A, C, C2 or E);
   - **false AI** (A, C, C2 or E predicted as B or F);
   - approved AI mistaken for unapproved (F predicted as B), and the reverse.
5. Every result, kept or failed, goes into the report with its limitations. Twelve trials show the method; they can't establish detection rates (L10).
