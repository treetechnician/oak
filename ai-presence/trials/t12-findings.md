# Findings for trial t12

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:38:20 to 2026-12-10 22:38:56
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 112, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 1 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 18 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 60 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**A**: several programs read application data within 1 s, no model contact (finding 1).

## Findings (2)

### 1. Medium · layer 1 automation
**A program read the application's data (several programs within 1 s).** 52 record(s) from bash (12033), head (12035), ls (12028), tail (12039) under parent process(es) 12019, 12032, login vacation, terminal pts0, over 0.0 s. No model contact by these processes was recorded. A person typing the same commands would leave the same kinds of records, only slower (L5).

- auditd 136971 22:38:20.183: ls (12028) lgetxattr .../SaveGames/<steam-id>
- auditd 136972 22:38:20.184: ls (12028) listxattr .../SaveGames/<steam-id>
- auditd 136973 22:38:20.184: ls (12028) openat .../SaveGames/<steam-id>
- auditd 136974 22:38:20.184: ls (12028) lgetxattr .../<steam-id>/04_GX_STV_MetaProgression_0000.sav
- auditd 136975 22:38:20.184: ls (12028) listxattr .../<steam-id>/04_GX_STV_MetaProgression_0000.sav
- auditd 136976 22:38:20.184: ls (12028) lgetxattr .../<steam-id>/00_GX_STV_SaveGame_0011.sav

### 2. Noise · layer application's own activity
**The application read its own data.** 60 record(s) by the game's own processes (Proton), from 22:38:30.315 to 22:38:46.207: GameThread (7637) 48, wineserver (7496) 12. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 137062 22:38:30.315: GameThread (7637) fgetxattr ?
- auditd 137063 22:38:30.315: GameThread (7637) fgetxattr ?
- auditd 137064 22:38:30.316: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` 965bb03d7ced22f5
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` 120c34f1ada2aaaf
- `game-trail.csv` a38432e9d1c2c2e1
- `ollama-journal.txt` 19c4e28b2f54ea8f
- `sampler.csv` 2bfa548afdaf0167
