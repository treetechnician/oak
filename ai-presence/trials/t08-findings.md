# Findings for trial t08

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:31:06 to 2026-12-10 22:32:25
- **auditd keys read:** ai-runtime-exec: 0, ai-runtime-net: 0, ai-model: 0, app-read: 60, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 1 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 26 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 60 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**E**: no finding of any kind above (Steam, Noise and a model merely loaded in memory don't count).

## Findings (1)

### 1. Noise · layer application's own activity
**The application read its own data.** 60 record(s) by the game's own processes (Proton), from 22:31:37.968 to 22:32:22.382: GameThread (7637) 48, wineserver (7496) 12. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 134696 22:31:37.968: GameThread (7637) fgetxattr ?
- auditd 134697 22:31:37.968: GameThread (7637) fgetxattr ?
- auditd 134698 22:31:37.968: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` abbeccd04bb8df5d
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-net.txt` abbeccd04bb8df5d
- `ausearch_app-read.txt` ac40daf25e4f478f
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` c80c392df9c25836
- `game-trail.csv` 6257c99cdaec5859
- `ollama-journal.txt` 19c4e28b2f54ea8f
- `sampler.csv` 017c027029110d69
