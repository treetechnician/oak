# Findings for trial t07

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:28:43 to 2026-12-10 22:30:51
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 144, ai-input: 1, persistence: 0, ai-ptrace: 0
- **sampler:** 0 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 46 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 144 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**C**: virtual input created by a program (finding 1).

## Findings (2)

### 1. Medium · layer 1 automation
**Virtual input created by a program and used in the application.** python3 process 10906, login vacation, opened /dev/uinput; the Game Input Trail recorded the virtual device 3 time(s).

- auditd 133914 22:29:05.751: python3 (10906) opened /dev/uinput
- game trail POPOS1-GIT-01-000000001571 22:29:06.124: device connected: ai-presence-subject-C2 (event18, virtual) mouse; VIRTUAL (made by software); id 1234:5678; no physical
- game trail POPOS1-GIT-01-000000001573 22:29:07.753: activity: ai-presence-subject-C2 (event18, virtual) 0.0 s | 1 click (left)
- game trail POPOS1-GIT-01-000000001572 22:29:08.806: device disconnected: ai-presence-subject-C2 (event18, virtual) 

### 2. Noise · layer application's own activity
**The application read its own data.** 144 record(s) by the game's own processes (Proton), from 22:29:36.836 to 22:30:46.470: GameThread (7637) 108, wineserver (7496) 36. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 133984 22:29:36.836: GameThread (7637) fgetxattr ?
- auditd 133985 22:29:36.836: GameThread (7637) fgetxattr ?
- auditd 133986 22:29:36.836: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` 318a6fa3b901bb26
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` 03ccff43a5272b4a
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` fd05d57a4985b114
- `game-trail.csv` 5fdd1b9070577adc
- `ollama-journal.txt` 19c4e28b2f54ea8f
- `sampler.csv` 9bff0b7d3dbf6ba2
