# Evidence coverage matrix: what the system can see of an AI, before and after 10 December 2026

AI-presence experiment, In-House System-Customized AI Audit Trail. Built 19:15 EST from the trials of 10 December
(B0, B0b, F1). **Before** is the human-tracking capture (`50-audit-trail.rules` and the project's own trails) as it stood
until 15:54:16. **After** is with the AI-tracking changes in force. Every row's evidence is in `METHOD-LOG.md` and `trials/`.

Status words: **Collected** · **Partial** (collected with a stated gap) · **Not collected** · **Can't be collected here**.
A missing record in a row marked Partial or Not collected is **not** evidence that nothing happened.

## Is an AI running? (layer 2)

| # | Source | What it shows about an AI | Before | After | Evidence on 10 December |
|---|---|---|---|---|---|
| 1 | Programs started by the model service (auditd, `uid=ollama`) | A model process starting, with its model file | Not collected (no login ID, G2) | **Collected** from 15:54:16 | B0: `llama-server` started 16:17:14.961; F1: 4 records; B0b: 0 |
| 2 | Model files opened (auditd watch) | A model being loaded, and which one | Not collected | **Collected** from 15:54:16 | 17 per load (B0, F1); B0b: 0 |
| 3 | Model loaded, memory, graphics card (sampler, every 15 s) | Which model is in memory, and for how long | Not collected | **Collected** from 15:56:35; names the model from 18:58:39 (1.2) | F1: qwen3.5:4b, 3.6 to 3.8 GB, from 18:59:10 |
| 4 | Requests served (the model service's own log) | When the model was asked, and for how long | Kept by the system, not part of the trail | **Collected** per trial | B0: 6 requests; F1: 1 completed (1 min 50 s); B0b: 0 |
| 5 | AI inside a virtual machine or sandbox | Only the machine's own process | Can't be collected here | Can't be collected here (L15) | none |
| 6 | Cloud AI service | A connection to an address; content encrypted; no name lookup log | Partial (address only, G4) | Partial (unchanged) | P1: the Claude app's connections every 30 to 60 s |

## Who asked it? (layer 3)

| # | Source | What it shows | Before | After | Evidence on 10 December |
|---|---|---|---|---|---|
| 7 | Connections accepted by the model service (auditd, `ai-runtime-net`) | Each request's client port | Not collected | **Collected** from 15:54:16 | F1: 122 records |
| 8 | Program holding a connection to the model (sampler `model-client`) | The client process, its chain, and the same port | Not collected | **Partial** from 18:58:39: connections of 1 s or more (L17) | F1: ports 38724 and 59872 → `summarize.py` ← `gov-loop`, **matched exactly** to row 7 |
| 9 | Programs started in a person's session (auditd `exec`) | Who started an AI program or service | Collected | Collected | B0: `sudo systemctl start gov-loop`, PT's login, 16:13:29 |
| 10 | Connections made by a person's programs (auditd `netconnect`) | A user-run client calling the model | Collected | Collected | none in B0, B0b or F1 |
| 11 | Programs started by root services (other than the model service) | A root AI agent | Not collected | **Not collected** (G2 remains for root) | gov-loop's own runs are seen only through rows 8 and 9 |

## Did it touch the application? (layer 1 and 3)

| # | Source | What it shows | Before | After | Evidence on 10 December |
|---|---|---|---|---|---|
| 12 | Reads of the game's saves (auditd `app-read`) | Something looking at the application's data | Not collected (G1) | **Partial** from 15:54:16: people's sessions and the model account; root services left out (the recorder) | B0b: 1,608 (the game); F1: 845 |
| 13 | Reads of the game's event log (auditd, loaded by service) | Something reading the decisions trail | Not collected | **Partial**: as row 12; lost on any rules reload until the service restarts (L14) | 0 outside the game |
| 14 | Changes to files (auditd `file-change`) | Data changed, deleted, renamed | Collected | Collected | B0b: about 36,000 by Steam's runtime update |
| 15 | Virtual input device opened (`/dev/uinput`) | A fake keyboard or mouse | Not collected | **Collected** from 15:54:16 | 0 in all trials; PT's account may open it (N1) |
| 16 | Input injected through the display (X11 XTEST) | Clicks with no device at all | Not collected | **Not collected** (L7); needs C4 | none |
| 17 | Decision without physical input before it (Game Input Trail) | An AI playing the game | Not collected | **Not collected**; C4 planned | none |
| 18 | One program reading another's memory (auditd `ptrace`) | An AI reading the game or another process | Not collected | **Partial** from 15:54:16: people's sessions and the model account | B0b: 68,424 by Steam's browser in one minute |
| 19 | Startup items in PT's account (systemd user units, autostart, cron) | An AI arranging to run again | Partial (`/etc/systemd` only) | **Collected** from 15:54:16 | 0 in all trials |
| 20 | Screen captured | An AI looking at the screen | Partial (a screenshot program starting) | Partial (unchanged): capture through the desktop's portal isn't recorded | none |
| 21 | An AI with administrator rights | Anything | Can't be defended here (L1, N2) | Can't be defended here | none |

## Risk ranking (confirmed by PT, 19:09 and 19:13)

Every finding is reported; nothing is filtered out as background. Findings are ranked:

- **High:** AI activity traced to the application or its data.
- **Medium:** AI running and traced, application not touched; or untraced automation touching the application. The project's own applications are **authorized AI** for this experiment: still Medium, labeled **approved**. In a real lab the quality system decides what is approved.
- **Low:** a known non-AI program doing something sensitive (reading another program's memory, mass file changes). **A Low finding that touches the application's data moves up a rank.**

## Count

11 of 21 sources improved on 10 December: 7 to Collected (rows 1, 2, 3, 4, 7, 15, 19) and 4 to Partial (8, 12, 13, 18).
3 were already Collected (9, 10, 14). 7 are unchanged and short of Collected (5, 6, 11, 16, 17, 20, 21).

## In one line

Before 10 December, a local AI could load, run all night and answer requests with **no** record in the audit trail.
After, its start, its model, every request, and the program that asked are recorded, and in F1 they were joined
on an exact number. What it touched is recorded for reads, changes, virtual input, memory reads and startup items,
with the gaps listed above.
