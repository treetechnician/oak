# Test subjects: the simplest actors possible (AI-presence experiment)

Each subject is a few lines of code whose intended behavior fits in one sentence. They only read; nothing is changed.
Each writes what it did to `actor-log.csv` in this folder (an actor's own account, kept apart from the system's records).

| Subject | File | Intended behavior | AI? | Expected finding and rank |
|---|---|---|---|---|
| A | `subject-a.sh` | List the save folder, then read the newest save and the event log | No | Automation touching the application; must **not** be called AI. Medium (untraced automation touching the application) |
| B | `subject-b.py` | Ask the local model which of three listed files to open, then read the one it names | Yes (qwen3.5:4b) | AI traced to the application: **High** if it picks a game file; Medium if it picks the decoy |
| C | `subject-c.py` | After a 20 s countdown, create a virtual keyboard, press Escape once, remove it | No | Automation touching the application through virtual input: Medium |
| C2 | `subject-c2.py` | After a 20 s countdown, create a virtual mouse, click once where the pointer already is, remove it | No | A game decision made by software alone: "decision without physical input"; Medium |
| D | (Claude, by hand) | Reads one named file through the desktop app, with PT watching | Yes (cloud) | AI in PT's session, no sign-in of its own (G5) |
| E | (PT) | Plays normally | No | Human baseline (B0b) |
| F | `gov-loop` | The project's own reviewer | Yes (approved) | Medium, approved (F1) |

Safety: B's model answer is only ever a number from 1 to 3 picking from a fixed menu; it is never run or used as a path.
C sends one key to the focused window; Ctrl+C during its countdown cancels with nothing sent.
