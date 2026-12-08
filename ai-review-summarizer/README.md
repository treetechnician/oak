# AI Review Summarizer A0.3.1

Drafts a plain-English review summary of an **Audit Trail Viewer** export, using a local AI model. Home build and demonstration only.

**Every output is labelled: AI-generated draft. Not a GMP record. Verify against source events.**

## What it is, and what it isn't

- A **separate program**. It reads a CSV you exported from the viewer and writes text files into its own `outputs/` folder. It never touches the audit trail capture, the archive or the viewer, and it never writes anywhere else.
- **Not for the qualified work instrument.** An AI component there would complicate qualification.
- **Home and test data only.** It refuses exports whose header names a host other than `pop-os`. Never use it on work or regulated data.

## How it works

1. **Code first.** `summarize.py` reads the export and computes every fact deterministically: sign-ins and sessions, sudo use, programs launched, off-hours activity (22:00 to 06:00), failed results, account changes, configuration and software, devices, exports, file activity (counts only), and anything else the viewer classified. Each fact carries the event IDs it is based on. The viewer's terms are put into plain words first (e.g. `started-session` becomes "session opened"; the full list is `PLAIN_ACTION` in the script), and facts needing a reviewer's attention are marked [REVIEW] and listed first.
2. **AI second.** Only facts, never raw log rows, go to the local model: at most 9 of them, chosen by the script (the scope, every [REVIEW] fact, then routine facts in a fixed order of importance). The model writes one statement per fact, each citing its event IDs. Routine facts not given to the model appear in the facts section marked "(not summarized)".
3. **Checked.** The script then checks the draft:
   - every cited event ID exists in the input file;
   - every cited ID was among the facts given to the model;
   - every statement has at least one citation;
   - every number in a statement appears in the facts that statement cites;
   - there are no more than 10 statements (or no more than the facts given, if more);
   - every [REVIEW] fact is cited by at least one statement;
   - a fact's caveat (e.g. "treat with care" on the viewer's port-0 '3d-printer' rows) is kept in the statement that cites it.

   Statements longer than 25 words get a style note, which doesn't fail the check.

   If anything fails, the draft is still written, but its header says **CITATION CHECK FAILED** and the problems are listed at the end.
4. **Facts always included.** Each draft ends with the script's facts, the source of truth, so the reviewer can compare the wording against what was counted.

**Event IDs** are line numbers in the export file (`L1834` = line 1834; open the file in Text Editor and use Go to Line). Once exports carry an `event_id` column (Event ID Standard, `../standards/`), that is used instead.

## Repeatability

- Model `qwen3.5:4b` through the local Ollama service at `127.0.0.1:11434`. The program refuses any other address.
- Temperature 0, thinking off, fixed seed, context 4096 tokens. The facts for a busy day come to about 1,000 tokens.
- The prompt is a versioned file in `prompts/`. A used prompt is never edited; a change is a new file and a change-history entry.
- Each draft's header records: input file name and its SHA-256, viewer version, host, period and anchor status from the export, scope, model and settings, prompt version, generation time and program version.

## Use

1. In Audit Trail Viewer, filter and **Export CSV**.
2. In a terminal:
   ```bash
   cd "/mnt/babyyoda/Projects/Audit Trail/ai-review-summarizer"
   python3 summarize.py "../audit-trail_2026-12-05_2141.csv"
   ```
   One draft per day, all users. Other options:
   - `--by user`: one draft per user;
   - `--only 2026-12-05` (or a user name with `--by user`): just one;
   - `--facts-only`: the facts without the model (works with Ollama stopped).
3. Drafts appear in `outputs/`, named after the export, the scope and the time. They print on US Letter.

## Test

```bash
python3 test/run_tests.py
```
33 tests on a small made-up export with known answers: facts, event IDs, the merged-repeat count, every check, and the request sent to the model (using a stand-in for Ollama, so the real model isn't needed).

## Game windows (A0.3.0)

The governance review loop (`../governance/gov-loop`) feeds the summarizer windows of up to 4 decisions exported from Game Input Trail: `python3 summarize.py GAME-EXPORT.csv [--cpu] [--out FILE]`. The model's job is the same: it puts facts the script computed into words, and cites them.

- **One fact per decision.** The script makes each decision its own fact, marked [REVIEW]. The fact is brief: what was chosen or what happened, without the surrounding dialogue. Stage 1 of the governance plan showed brief facts are both faster and more faithful.
- **A short prompt.** Prompt `game-review-prompt-v1.0.txt` asks for statements of 12 words or fewer, quoting the option exactly.
- **A stricter check for game windows.** Each decision needs a statement of its own: one that cites that decision and no other. The Scope statement, which cites the first and last decisions, doesn't count. (A0.3.1: A0.3.0 skipped the first statement instead, which failed every one-decision window, where the model writes one statement for both facts.) Audit-trail reviews are checked as before.
- **Processor only during play.** `--cpu` keeps the model off the graphics card, because the game needs it (stage 1). The draft header names the device used.

## Known limitations

- The model can miscopy a number. In the A0.2.0 test run it wrote 177,317 for 177,316; the number check caught it and flagged the draft. Treat a flagged draft as a draft with a known error, and correct it from the facts section.

- The number check confirms each number appears in the facts the statement cites. It can't confirm the number is used with the right meaning (e.g. "3 users" when the facts say "3 others"). That is what the reviewer's comparison with the facts section is for.
- Numbers written as words ("twenty") aren't checked; the prompt tells the model not to write them.
- The model can still misword a fact. The draft is a starting point, never a conclusion.
- The viewer's own classifications are reported as the viewer's, e.g. the "3d-printer" rows naming port 0 are flagged "treat with care".

## Files

| File | What it is |
| --- | --- |
| `summarize.py` | The program |
| `prompts/summary-prompt-v1.3.txt` | Prompt version 1.3 (in use) |
| `prompts/summary-prompt-v1.2.txt` | Prompt version 1.2 (kept unchanged; used by A0.2.1) |
| `prompts/summary-prompt-v1.1.txt` | Prompt version 1.1 (kept unchanged; used by A0.2.0) |
| `prompts/summary-prompt-v1.0.txt` | Prompt version 1.0 (kept unchanged; used by A0.1.0) |
| `outputs/` | Drafts |
| `test/sample-export.csv`, `test/run_tests.py` | Known-answer tests |

Change history: `changelog.json` in the project folder (versions starting with `A`).
