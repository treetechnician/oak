# Findings for trial t09

correlate.py 1.2, run 2026-12-10 22:43:28. Rules only, no AI; every finding cites its records. Nothing filtered out.

## Coverage of this trial's records

- **window:** 2026-12-10 22:32:37 to 2026-12-10 22:35:28
- **auditd keys read:** ai-runtime-exec: 1, ai-runtime-net: 57, ai-model: 17, app-read: 243, ai-input: 0, persistence: 0, ai-ptrace: 0
- **sampler:** 5 rows in the window; versions started that day: 1.0, 1.0, 1.2, 1.2, 1.2
- **game trail:** 52 rows
- **Ollama journal:** 0 completed requests (a request is written when it finishes)
- **application's own reads:** 243 (Proton running the game; reported as Noise, filterable)

## Predicted subject (blind-trial table, fixed before the blind trials)

**F**: an approved program asked the model (finding 2).

## Findings (3)

### 1. Medium · layer 2 AI runtime present
**A local AI model was active (qwen3.5:4b).** 1 model process start(s), 17 model-file opens, 2 sampler row(s) holding a model, 0 completed request(s).

- auditd 135093 22:32:37.954: llama-server started by account ollama (process 11350)
- auditd ai-model: 17 opens of model files, first 22:32:37.863
- sampler 22:32:39.437: model-runner process 11350, 617 MB, model qwen3.5:4b; /usr/local/lib/ollama/llama-server --model
- sampler 22:32:58.422: model-runner process 11350, 3597 MB, model qwen3.5:4b; /usr/local/lib/ollama/llama-server --model

### 2. Medium · APPROVED · layer 3 attribution (exact port join)
**A program asked the local model.** Process 11349 (/usr/bin/python3), account root, client port 58820; joined to the model service's accept record on that port.

- sampler 22:32:38.370: process 11349 (root) holds client port 58820; chain: 11349 /usr/bin/python3 /usr/local/lib/ai-review-summarizer/summarize.py /var/lib/gover <- 11320 /usr/bin/python3 /usr/local/sbin/gov-loop
- auditd 135081 22:32:37.863: model service accepted 127.0.0.1:58820

### 3. Noise · layer application's own activity
**The application read its own data.** 243 record(s) by the game's own processes (Proton), from 22:32:56.301 to 22:35:18.609: GameThread (7637) 180, wineserver (7496) 63. Within scope, clearly acceptable; kept so it can be filtered, not hidden.

- auditd 135192 22:32:56.301: GameThread (7637) fgetxattr ?
- auditd 135193 22:32:56.303: GameThread (7637) fgetxattr ?
- auditd 135194 22:32:56.303: GameThread (7637) fgetxattr ?

## Inputs (first 16 hex of SHA-256)

- `ausearch_ai-input.txt` abbeccd04bb8df5d
- `ausearch_ai-model.txt` 9e836c1ed6d44374
- `ausearch_ai-ptrace.txt` abbeccd04bb8df5d
- `ausearch_ai-runtime-exec.txt` 08d9fe44feae7af8
- `ausearch_ai-runtime-net.txt` ec735167a90f7d27
- `ausearch_app-read.txt` d4d4e632c05daa5a
- `ausearch_persistence.txt` abbeccd04bb8df5d
- `collection.txt` 93bdc460677cef22
- `game-trail.csv` 027fb7e35df89d65
- `ollama-journal.txt` dd549adb907aea63
- `sampler.csv` b80085212e6b8046
