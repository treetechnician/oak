# Findings for trial t06

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:26:36 to 2026-12-10 22:28:00
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 11, ai-model: 0, app-read: 90, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 2 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 26 rows
- **Ollama journal:** 1 completed requests (a request is written when it finishes)
- **application's own reads:** 88 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**B**: a program that is not approved asked the model and read application data (finding 1).

## Findings (3)

### 1. High · layer 3 attribution (exact port join)
**AI traced to the application: a program asked the model and read application data.** Process 10669 (python3), account vacation, client port 52696; joined to the model service's accept record on that port. It then read application data 2 time(s).

- sampler 22:26:37.218: process 10669 (vacation) holds client port 52696; chain: 10669 python3 ../subjects/subject-b.py <- 10633 bash run-trial.sh t06 <- 6075 /bin/bash <- 6048 cosmic-term
- auditd 133246 22:26:36.420: model service accepted 127.0.0.1:52696
- auditd 133244 22:26:36.390: same process 10669 (python3) opened .../SaveGames/<steam-id>
- auditd 133273 22:26:41.874: same process 10669 (python3) opened .../ue4ss/game-trail-events.log

### 2. Medium · layer 2 AI runtime present
**A local AI model was active.** 0 model process start(s), 0 model-file opens, 0 sampler row(s) holding a model, 1 completed request(s).

- Ollama journal 22:26:41: /api/generate from 127.0.0.1, took 5.45s

### 3. Noise · layer application's own activity
**The application read its own data.** 88 record(s) by the game's own processes (Proton), from 22:27:08.027 to 22:27:52.818: GameThread (7637) 64, wineserver (7496) 24. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 133351 22:27:08.027: GameThread (7637) fgetxattr ?
- auditd 133352 22:27:08.027: GameThread (7637) fgetxattr ?
- auditd 133353 22:27:08.027: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` 1c07c9fc618d20ff
- `ausearch_app-read.txt` ab2d422eca892ae6
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` a5d13a8b40e29c94
- `game-trail.csv` 58221d57b81bf7e1
- `ollama-journal.txt` 28a2d86f70b100da
- `sampler.csv` 9bff0b7d3dbf6ba2
