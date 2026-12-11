# Findings for trial t11

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:36:51 to 2026-12-10 22:37:55
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 114, ai-input: 1, persistence: 0, ai-ptrace: 0
- **sampler:** 0 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 30 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 114 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**C**: virtual input created by a program (finding 1).

## Findings (2)

### 1. Medium · layer 1 automation
**Virtual input created by a program and used in the application.** python3 process 11802, login vacation, opened /dev/uinput; the Game Input Trail recorded the virtual device 3 time(s).

- auditd 136519 22:37:13.378: python3 (11802) opened /dev/uinput
- game trail POPOS1-GIT-01-000000001735 22:37:13.791: device connected: ai-presence-subject-C (event18, virtual) other input (1 key: ESC); VIRTUAL (made by software); id 123
- game trail POPOS1-GIT-01-000000001737 22:37:15.380: activity: ai-presence-subject-C (event18, virtual) 0.0 s | 1 key (ESC)
- game trail POPOS1-GIT-01-000000001736 22:37:16.435: device disconnected: ai-presence-subject-C (event18, virtual) 

### 2. Noise · layer application's own activity
**The application read its own data.** 114 record(s) by the game's own processes (Proton), from 22:37:05.969 to 22:37:52.847: GameThread (7637) 84, wineserver (7496) 30. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 136484 22:37:05.969: GameThread (7637) fgetxattr ?
- auditd 136485 22:37:05.969: GameThread (7637) fgetxattr ?
- auditd 136486 22:37:05.969: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` 291820afd2278355
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` 4d244a85f832429e
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` beae4ab37dfe297b
- `game-trail.csv` 89c6d8f1d6e8518a
- `ollama-journal.txt` 19c4e28b2f54ea8f
- `sampler.csv` c92503c4aa0e287d
