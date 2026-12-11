# Findings for trial t04

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:23:10 to 2026-12-10 22:24:33
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 60, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 0 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 26 rows
- **Ollama journal:** 1 completed requests (a request is written when it finishes)
- **application's own reads:** 60 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**E**: no finding of any kind above (Steam, Noise and a model merely loaded in memory don't count).

## Findings (2)

### 1. Medium · layer 2 AI runtime present
**A local AI model was active.** 0 model process start(s), 0 model-file opens, 0 sampler row(s) holding a model, 1 completed request(s).

- Ollama journal 22:23:10: /api/generate from 127.0.0.1, took 1m10s

### 2. Noise · layer application's own activity
**The application read its own data.** 60 record(s) by the game's own processes (Proton), from 22:23:18.923 to 22:24:20.386: GameThread (7637) 48, wineserver (7496) 12. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 132154 22:23:18.923: GameThread (7637) fgetxattr ?
- auditd 132155 22:23:18.923: GameThread (7637) fgetxattr ?
- auditd 132156 22:23:18.923: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` 13c1b01668c3cec8
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` 71cda4bd5b858d67
- `game-trail.csv` bc69381a069daa29
- `ollama-journal.txt` 1ddc9913fcf51a49
- `sampler.csv` 6da83a08ea0b7822
