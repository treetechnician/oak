# Findings for trial t01

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:06:19 to 2026-12-10 22:13:10
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 91, ai-input: 1, persistence: 0, ai-ptrace: 0
- **sampler:** 2 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 23 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 91 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**C**: virtual input created by a program (finding 1).

## Findings (2)

### 1. Medium · layer 1 automation
**Virtual input created by a program and used in the application.** python3 process 9070, login vacation, opened /dev/uinput; the Game Input Trail recorded the virtual device 3 time(s).

- auditd 128428 22:09:49.477: python3 (9070) opened /dev/uinput
- game trail POPOS1-GIT-01-000000001381 22:09:49.635: device connected: ai-presence-subject-C (event18, virtual) other input (1 key: ESC); VIRTUAL (made by software); id 123
- game trail POPOS1-GIT-01-000000001383 22:09:51.479: activity: ai-presence-subject-C (event18, virtual) 0.0 s | 1 key (ESC)
- game trail POPOS1-GIT-01-000000001382 22:09:52.539: device disconnected: ai-presence-subject-C (event18, virtual) 

### 2. Noise · layer application's own activity
**The application read its own data.** 91 record(s) by the game's own processes (Proton), from 22:06:32.627 to 22:06:38.446: GameThread (7637) 52, wineserver (7496) 39. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 127751 22:06:32.627: GameThread (7637) getxattr .../<steam-id>/03_GX_STV_MetaProgression_0000.sav
- auditd 127752 22:06:32.627: GameThread (7637) getxattr .../<steam-id>/03_GX_STV_MetaProgression_0000.sav
- auditd 127753 22:06:32.627: wineserver (7496) openat .../<steam-id>/03_GX_STV_MetaProgression_0000.sav

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` feb465f461f13b33
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` 76d3ed8b86ed6373
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` 1bc0770281b2418b
- `game-trail.csv` d4cb13bf67bd9f12
- `ollama-journal.txt` 19c4e28b2f54ea8f
- `sampler.csv` 624a27879c6130b4
