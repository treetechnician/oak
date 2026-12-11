# Findings for trial t02

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:16:32 to 2026-12-10 22:17:06
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 4, ai-input: 1, persistence: 0, ai-ptrace: 0
- **sampler:** 0 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 6 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 4 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**C**: virtual input created by a program (finding 1).

## Findings (2)

### 1. Medium · layer 1 automation
**Virtual input created by a program and used in the application.** python3 process 9447, login vacation, opened /dev/uinput; the Game Input Trail recorded the virtual device 3 time(s).

- auditd 130011 22:16:54.636: python3 (9447) opened /dev/uinput
- game trail POPOS1-GIT-01-000000001407 22:16:55.011: device connected: ai-presence-subject-C2 (event18, virtual) mouse; VIRTUAL (made by software); id 1234:5678; no physical
- game trail POPOS1-GIT-01-000000001409 22:16:56.410: activity: Razer Razer Cynosa V2 (event2); ai-presence-subjec 0.2 s | 1 click (left) | 2 keys (LEFTALT, TAB)
- game trail POPOS1-GIT-01-000000001408 22:16:57.690: device disconnected: ai-presence-subject-C2 (event18, virtual) 

### 2. Noise · layer application's own activity
**The application read its own data.** 4 record(s) by the game's own processes (Proton), from 22:16:48.300 to 22:16:48.300: GameThread (7637) 4. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 129996 22:16:48.300: GameThread (7637) fgetxattr ?
- auditd 129997 22:16:48.300: GameThread (7637) fgetxattr ?
- auditd 129998 22:16:48.300: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` 04e3b489b8b424e9
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` c7d331c1dc0538b2
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` 5695a523e918d38e
- `game-trail.csv` f03596b7318567cc
- `ollama-journal.txt` 19c4e28b2f54ea8f
- `sampler.csv` 624a27879c6130b4
