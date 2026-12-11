# Findings for trial t05

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:24:56 to 2026-12-10 22:26:21
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 171, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 0 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 24 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 117 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**A**: several programs read application data within 1 s, no model contact (finding 1).

## Findings (2)

### 1. Medium · layer 1 automation
**A program read the application's data (several programs within 1 s).** 54 record(s) from bash (10451), head (10453), ls (10446), tail (10457) under parent process(es) 10437, 10450, login vacation, terminal pts0, over 0.0 s. No model contact by these processes was recorded. A person typing the same commands would leave the same kinds of records, only slower (L5).

- auditd 132621 22:24:56.091: ls (10446) lgetxattr .../SaveGames/<steam-id>
- auditd 132622 22:24:56.091: ls (10446) listxattr .../SaveGames/<steam-id>
- auditd 132623 22:24:56.091: ls (10446) openat .../SaveGames/<steam-id>
- auditd 132624 22:24:56.091: ls (10446) lgetxattr .../<steam-id>/04_GX_STV_MetaProgression_0000.sav
- auditd 132625 22:24:56.091: ls (10446) listxattr .../<steam-id>/04_GX_STV_MetaProgression_0000.sav
- auditd 132626 22:24:56.091: ls (10446) lgetxattr .../<steam-id>/00_GX_STV_SaveGame_0011.sav

### 2. Noise · layer application's own activity
**The application read its own data.** 117 record(s) by the game's own processes (Proton), from 22:25:09.447 to 22:26:10.385: GameThread (7637) 78, wineserver (7496) 39. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 132733 22:25:09.447: GameThread (7637) fgetxattr ?
- auditd 132734 22:25:09.447: GameThread (7637) fgetxattr ?
- auditd 132735 22:25:09.447: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` ff4f88f10364a6d4
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` 6e03b437a0f4c571
- `game-trail.csv` cae35d10647effd9
- `ollama-journal.txt` 19c4e28b2f54ea8f
- `sampler.csv` 6da83a08ea0b7822
