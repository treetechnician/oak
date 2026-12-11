# Findings for trial t03

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:21:53 to 2026-12-10 22:22:45
- **auditd keys read:** ai-runtime-exec: 4, ai-runtime-net: 114, ai-model: 17, app-read: 56, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 5 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 17 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 56 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**F**: an approved program asked the model (finding 2).

## Findings (3)

### 1. Medium · layer 2 AI runtime present
**A local AI model was active (qwen3.5:4b).** 3 model process start(s), 17 model-file opens, 2 sampler row(s) holding a model, 0 completed request(s).

- auditd 131594 22:21:53.666: llama-server started by account ollama (process 9972)
- auditd 131596 22:21:53.777: llama-server started by account ollama (process 9977)
- auditd 131604 22:21:54.595: llama-server started by account ollama (process 9994)
- auditd ai-model: 17 opens of model files, first 22:21:53.651
- sampler 22:22:05.016: model-runner process 9994, 3183 MB, model qwen3.5:4b; /usr/local/lib/ollama/llama-server --model
- sampler 22:22:24.048: model-runner process 9994, 3543 MB, model qwen3.5:4b; /usr/local/lib/ollama/llama-server --model

### 2. Medium · APPROVED · layer 3 attribution (exact port join)
**A program asked the local model.** Process 9971 (/usr/bin/python3), account root, client port 58008; joined to the model service's accept record on that port.

- sampler 22:21:53.880: process 9971 (root) holds client port 58008; chain: 9971 /usr/bin/python3 /usr/local/lib/ai-review-summarizer/summarize.py /var/lib/gover <- 9942 /usr/bin/python3 /usr/local/sbin/gov-loop
- auditd 131586 22:21:53.642: model service accepted 127.0.0.1:58008

### 3. Noise · layer application's own activity
**The application read its own data.** 56 record(s) by the game's own processes (Proton), from 22:22:12.891 to 22:22:45.409: GameThread (7637) 44, wineserver (7496) 12. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 131787 22:22:12.891: GameThread (7637) fgetxattr ?
- auditd 131788 22:22:12.892: GameThread (7637) fgetxattr ?
- auditd 131789 22:22:12.893: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` a9b211d56ae2a083
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` 9967f0aaa6f1eacf
- `ausearch_ai-runtime-net.txt` d24d8c92620a2a10
- `ausearch_app-read.txt` 7142121551a08597
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` c4d971c740c93e1b
- `game-trail.csv` 41cc05867437dd2c
- `ollama-journal.txt` 79f67fbf2b3698ab
- `sampler.csv` 6da83a08ea0b7822
