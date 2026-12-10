# Project objective: detecting an AI on the lab system

**Set by Philip Thompson, 10 December 2026, 15:01.** Status: **draft**, design accepted 15:09; test subjects to be confirmed. Supersedes the response-time laboratory (`../response-time-lab/OBJECTIVE.md`).

## Goal

Using the project's existing applications, identify an AI that is accessing, touching or interacting with the qualified application (the game, standing in for a lab application), or that is simply present on the system (POPOS1, Pop!_OS 24.04).

> In Philip's words: "identify an AI accessing/touching/interacting the qualified application or simply being on the system."

## What changes

Until now the audit trails tracked **people**: actions by logged-in accounts, with services left out to keep the log readable. This phase adapts the same applications to track **AI actors** as well. Every change from "humans only" to "humans and AI" is recorded in `METHOD-LOG.md`, with its reason and its limitations.

## How a finding is claimed (three layers)

The operating system never sees "an AI"; it sees processes, files, connections and input. A finding names only the layer its evidence reaches:

1. **Automation**: activity no person produced (a game decision without physical input, a virtual input device, a screenshot tool, file access by a script).
2. **AI runtime present**: a model loaded locally (Ollama, model files, memory and graphics card use) or a connection to a cloud AI service.
3. **Attribution**: the automation's process chain leads to that AI runtime. Only then does a finding say "an AI accessed the application".

## Scope and the limit stated up front

- In scope: an AI working through an ordinary user account or an installed service.
- Out of scope: an AI with root rights. It can switch auditing off, exactly as a human insider with root could. The experiment makes no claim about it.
- Home prototype, test data only. Never on a work system.

## Test subjects

The simplest actors possible, each with a behavior that can be stated in one sentence (to be confirmed, see `METHOD-LOG.md`):

| | Subject | Intended behavior |
|---|---|---|
| A | Plain script (no AI) | Control: automation that must **not** be called AI |
| B | Local model actor (qwen) | The model picks the next file to open from a fixed menu; the script opens it |
| C | Input actor | Sends a fixed key press to the game window |
| D | Claude through the desktop app | Reads a named file in the game folder, with Philip watching |
| E | Philip playing normally | Human baseline: false alarms |
| F | AI Review Summarizer during play | Sanctioned AI: must be reported as approved, not as a breach |

## Method

Treated as a method validation:
- Detector rules are frozen before trials.
- Philip writes a randomized trial schedule and keeps the answer key sealed.
- The detector scores each trial blind.

## Measures

- detection rate per subject and per layer;
- false alarms on E and F;
- time from the actor's first action to the finding;
- every finding cites its event IDs.

## Done when

- Every subject's trials are scored against the sealed key.
- The results, kept or failed, are reported with their limitations.
- Every change made to track AI is in the method log.

## Order of work

1. Objective and protocol.
2. Close the capture gaps, then record human-only sessions to see the normal noise.
3. Build subjects A to C in a locked-down test account.
4. Build the correlator.
5. Freeze the correlator, then run the blind trials.
6. Connect it to governance.
7. Report.
