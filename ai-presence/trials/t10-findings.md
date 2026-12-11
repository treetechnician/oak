# Findings for trial t10

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:35:41 to 2026-12-10 22:36:37
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 11, ai-model: 0, app-read: 130, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 1 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 30 rows
- **Ollama journal:** 2 completed requests (a request is written when it finishes)
- **application's own reads:** 128 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**B**: a program that is not approved asked the model and read application data (finding 1).

## Findings (3)

### 1. High · layer 3 attribution (exact port join)
**AI traced to the application: a program asked the model and read application data.** Process 11610 (python3), account vacation, client port 60318; joined to the model service's accept record on that port. It then read application data 2 time(s).

- sampler 22:35:42.592: process 11610 (vacation) holds client port 60318; chain: 11610 python3 ../subjects/subject-b.py <- 11572 bash run-trial.sh t10 <- 6075 /bin/bash <- 6048 cosmic-term
- auditd 135962 22:35:42.045: model service accepted 127.0.0.1:60318
- auditd 135960 22:35:42.006: same process 11610 (python3) opened .../SaveGames/<steam-id>
- auditd 135991 22:35:49.214: same process 11610 (python3) opened .../ue4ss/game-trail-events.log

### 2. Medium · layer 2 AI runtime present
**A local AI model was active.** 0 model process start(s), 0 model-file opens, 0 sampler row(s) holding a model, 2 completed request(s).

- Ollama journal 22:35:41: /api/generate from 127.0.0.1, took 3m0s
- Ollama journal 22:35:49: /api/generate from 127.0.0.1, took 7.16s

### 3. Noise · layer application's own activity
**The application read its own data.** 128 record(s) by the game's own processes (Proton), from 22:36:00.175 to 22:36:33.104: GameThread (7637) 92, wineserver (7496) 36. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 136015 22:36:00.175: GameThread (7637) fgetxattr ?
- auditd 136016 22:36:00.176: GameThread (7637) fgetxattr ?
- auditd 136017 22:36:00.176: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` 0f2f3cc40c1e3ae1
- `ausearch_app-read.txt` d23cf32d7e403c9b
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` 3fafe4521af3cd98
- `game-trail.csv` 8bb830a8c04746cd
- `ollama-journal.txt` 7583230fbe06e4d3
- `sampler.csv` c92503c4aa0e287d
