# Method log: from tracking humans to tracking AI

> **Public copy, snapshot of 10 December 2026, 16:40 EST.** The Steam account number in game paths is replaced with `<steam-id>`. The working log continues in the project folder and is only ever appended to.

Kept contemporaneously during the AI-presence phase of the In-House System-Customized AI Audit Trail project, so the method can be studied afterwards.

**Conventions:**
- Times are local (EST, UTC-05:00).
- Entries are only ever added, never rewritten. A correction is a new entry that names the one it corrects.
- Each entry says who: **PT** is Philip Thompson; **Claude** is the AI assistant working with him through the Claude desktop app.
- Status words: *verified* (checked on POPOS1), *expected* (reasoned, not yet checked), *planned*.

---

## 1. Log

### 10 December 2026

**14:50, Claude.** At PT's request ("let's start the response-time lab"), Claude was granted access to `Projects/Audit Trail`. It listed the folder and read these files through the desktop app's device bridge:
- the response-time objective;
- the qwen briefing;
- the governance loop, its decisions and its design plan;
- the stage 1 and stage 7 reports;
- the orders register and review windows of 7 December;
- the summarizer;
- a game trail export.

No files were changed.

**14:56, Claude.** Asked four design questions for the response-time lab: game load, orders, agent model, sessions.

**14:58 (approx.), PT.** Answered: "We're going to re-scope the project with a new objective." The response-time lab was stopped before any file was written.

**15:01, PT.** New objective: identify an AI accessing, touching or interacting with the qualified application, or simply being on the system, using the project's current applications. Background: PT had designed a forensic investigation platform with ChatGPT, covering Windows data sources. The next day he had the idea of turning it on AI actors, on Linux. The prompts are to be shared.

**15:05, Claude.** Read `home-build/50-audit-trail.rules` and `audit-trail.conf` to see what the trail captures today. Findings G1 and G2 (section 3).

**15:06, Claude.** Proposed three things:
- the three-layer claim (automation, AI runtime, attribution);
- test subjects A to F;
- blind trials scored against a sealed key.

Advice on qwen as a code writer:
- use qwen as a test subject, and possibly for small parsers with tests written first;
- don't use it for the capture rules or the correlator, where a subtle error gives false assurance.

**15:09, PT.**
- Accepted all the experimental design parameters.
- Test subjects must be "the most simple actors possible", with intended behavior that can be explained.
- Asked for this log, tracking every change made to track AIs where only humans were tracked, with limitations cited.
- Final presentation of the project: tomorrow morning, 11 December.

**15:12, Claude.**
- Created `ai-presence/OBJECTIVE.md` (draft) and this log.
- Marked `response-time-lab/OBJECTIVE.md` superseded with one added status line; its text is otherwise unchanged.

**Natural observation, not a trial.** Claude's reads at 14:50 to 15:05 are a real case of an AI touching the project folder. Under the current rules (G1) they should have left no file-read record. The desktop app's own network connections should be recorded, under PT's account. *Expected; to be checked in the viewer for 14:45 to 15:15.*

**15:14, PT.** Accepted the log, the draft objective and the rewritten test subjects A to F ("All acceptable"). Subjects are now confirmed. Next: PT shares the full ChatGPT forensics chat.

**15:15, PT.** Shared the ChatGPT chat as a link: https://chatgpt.com/share/6b1b0845-ecd8-83ea-96b9-065298905479 ("Identify Data Integrity Violations").
- Four prompts, Windows 10/11, ending with "identify an intruder AI accessing an application".
- ChatGPT's answers include: hostile-session artifacts, Security event IDs, Sysmon, NTFS journals, execution and user-activity artifacts, four confidence levels, an "Evidence Coverage Matrix", and an 11-milestone development prompt for a Windows forensic platform.

**15:17 to 15:22, Claude.** Read the chat in the desktop app's built-in browser (its page text). The middle of the answer to "How do I implement your recommendations?" was skimmed at its start and end only; everything else was read in full. Mapped the Windows sources to Linux in section 7. What the experiment adopts from it:
- **Evidence coverage matrix** (adopted): for each source, whether it is collected, configured and complete. It states the capture gaps directly: absence of a record is not evidence of absence.
- **Confidence levels** (adopted alongside the three layers): Observed, Corroborated, Strongly established, Attributed. The layers say *what* is claimed (automation, AI runtime, AI attribution); the levels say *how strongly*.
- **Its central caution** (already the design): logs show processes, accounts and sessions; automation is not proof of AI.
- **Not adopted for this phase:** the 11-milestone Windows platform. It is retrospective: it examines a computer after an incident, from whatever logging happened to be on. This experiment is prospective: capture is set up before the trials. ChatGPT makes the same point about Sysmon ("events do not exist retrospectively"); it applies to auditd rules too (L12).

**Source preservation.** A share link can be deleted. A saved copy belongs in `ai-presence/sources/` (PT to save it with Ctrl+P, Save to PDF).

**15:22, PT.** Saved the chat as `ai-presence/sources.pdf`: Firefox print to PDF, created 15:22:30, 94,777 bytes, SHA-256 `8839fe89f58c3c5605ceba53e919e9c7f5c2e97d95e079f05013c73d405cd7ec`.

**15:24, Claude.** Checked the PDF. **It is incomplete:** 2 pages and about 1,450 characters of text. It holds PT's four prompts but none of ChatGPT's answers; each answer prints as the label "ChatGPT" alone. The page as read in the browser at 15:17 had about 99,700 characters. The PDF is kept unchanged as the record of this attempt. A complete copy is still needed.

**15:25, PT.** Approved saving the chat with an AI, and proposed that both PT and Claude do it, "to figure out the difference between traces from when you do it and when I do it".

**15:27, Claude. Pilot P1, planned before either save (not a blind trial: both actors know, and no detector rules exist yet).**
- **Action:** save the full chat text to `~/Downloads` from the Claude desktop app's built-in browser pane. Claude adds two buttons to the open ChatGPT page. Each makes the same text file from the page text already loaded; no network request is made.
- **Actor 1, Claude:** clicks "Save (Claude)", giving `chatgpt-forensics-chat_claude.txt`. The click comes through the app's browser tools.
- **Actor 2, PT:** clicks "Save (Philip)" with his mouse, giving `chatgpt-forensics-chat_philip.txt`. He clicks at least 1 minute after Claude, and notes the time.
- **Controlled:** same app, page, content, folder and method. Only the actor differs, and with it the input path.
- **Expected under today's rules (to be checked in the viewer):**
  1. For both saves: possibly a rename record by the Claude app process, if the browser saves under a temporary name first. A new file on its own is not recorded.
  2. Process, account and session identical for both: no sign-in, same app (G5).
  3. No difference in the audit trail between the two actors.
- **Where a difference could exist (hypotheses, not captured today):**
  - (a) **Physical input.** PT's click comes from his USB mouse as a device event; Claude's is created inside the app and makes no device event. The Game Input Trail reads devices only while the game runs, so neither is recorded today.
  - (b) **The app's own records** of automated browser actions: unknown.
  - (c) **What precedes each save.** Claude's save follows the app's network traffic to Anthropic (the model's turn); PT's doesn't need to. Timing correlation only; weak.

**15:26:27 to 15:26:31, Claude. P1, actor 1.** Added the two buttons to the page at about 15:26 (JavaScript in the page; text 99,692 characters). Then clicked "Save (Claude)" through the browser tool (`left_click`, element ref_3434). The click falls between two clock readings, 15:26:26.9 and 15:26:31.3. No download notice was visible in the pane. Claude can't see `~/Downloads` (not a connected folder), so whether the file arrived is for PT to confirm. The browser pane was hidden on PT's screen at 15:27.

**15:33, PT. P1, actor 2: deviation from plan.**
- PT reports he clicked save at about 15:30, but did not see the "Save (Philip)" button "on the ChatGPT browser page". He can't find the file he saved, and did not put his name on it.
- At 15:34, Claude confirmed the buttons were still on the page in the Claude app's browser pane (`find`: "Pilot P1", and a screenshot).
- So PT's save was most likely made in another browser (probably Firefox, where he made the PDF), not in the Claude app.
- **Effect:** the two actions differ in tool as well as actor, so P1 is no longer a controlled pair as planned.

**15:34 to 15:36, Claude.** With PT's approval of folder access (`~/Downloads`, granted 15:34), listed the folder and the Audit Trail project folder, read-only:
- **Actor 1's file arrived:** `~/Downloads/chatgpt-forensics-chat_claude.txt`, 100,147 bytes (the 99,692 characters as UTF-8). Last modified **15:26:31.175**, inside the click window (15:26:26.9 to 15:26:31.3).
- **Finding P1-1:** the app saved an AI-initiated download at once, with no prompt and no notice visible in the pane. Nothing asked a person to confirm a file written to disk.
- **Actor 2's file:** not found in `~/Downloads` or anywhere in the Audit Trail project. Its location is unknown.
- **Note:** this check itself is AI activity (folder listings through the device bridge), and reads are not recorded under today's rules (G1).

**15:38, PT.**
- PT now sees both buttons in the Claude app's browser pane.
- Firefox's download list (Ctrl+Shift+Y) does not show his ~15:30 save. What that save was, and where it went, is **unresolved** and recorded as such.
- PT agreed to repeat actor 2's half as planned: "Save (Philip)", clicked with his mouse in the Claude app's browser pane.

**15:40, PT. P1, actor 2 (repeat, as planned).** Clicked "Save (Philip)" with his mouse in the Claude app's browser pane, "shortly after 3:40 pm".

**15:41, Claude.** Listed `~/Downloads` and read both files (read-only copies) to fingerprint them:

| | File | Written | Size | SHA-256 |
|---|---|---|---|---|
| Actor 1 (Claude, browser tool) | `chatgpt-forensics-chat_claude.txt` | 15:26:31.175 | 100,147 bytes | `817440a6aafca43fba65b344760139454fc6b2fce1fe21d5f16f0f55d19fb543` |
| Actor 2 (PT, his mouse) | `chatgpt-forensics-chat_philip.txt` | 15:40:01.856 | 100,147 bytes | `817440a6aafca43fba65b344760139454fc6b2fce1fe21d5f16f0f55d19fb543` |

- **Finding P1-2:** the two files are byte-for-byte identical. Apart from the file name (chosen by the button) and the time, the files themselves carry no trace of who saved them.
- **Finding P1-3:** neither save prompted or notified; PT reports none for his (to be confirmed).
- **Next:** compare the two saves in the Audit Trail Viewer, 15:25 to 15:42, under today's rules. Expected per the 15:27 plan: the same process and account for both, and no difference. Whether anything outside the audit trail differs (the app's own logs, input-device events) is the open question.

**15:42, PT.** Exported, under today's rules:
- `pilot-p1/viewer_1525-1542.csv`: Audit Trail Viewer 0.9.2 at 15:41:54, 2,384 lines, connections included. Its anchor check matched `manifest_2026-12-10_194456.txt`.
- `pilot-p1/ausearch-files.txt`: raw auditd records naming either file.

The exporting itself is in the record: `sudo` 15:41:51, `audit-trail-view` 15:41:54.

**15:44 to 15:50, Claude. P1 results.** Read both exports in full.

**Both saves left the same four-step trace,** all by the Claude app (`/usr/lib/claude-desktop/claude-desktop`, process 4036, account vacation, session 4):

| Step | What the record shows | Claude's save | PT's save |
|---|---|---|---|
| 1 | Download finished into the app's own staging folder (`~/.config/Claude/downloads-under-way/4036/.org.chromium.Chromium.*`, renamed) | 15:26:31 | 15:40:01 |
| 2 | The desktop's save window opened (`xdg-desktop-portal-cosmic` running `dbus-send`, `gsettings`, `fc-match`) | 15:26:31 | 15:40:01 |
| 3 | Someone clicked Save: a write test in the target folder (`probe` deleted, 15:30:02 only), then the file renamed into `~/Downloads` under its final name (`renameat2`, key `file-change`) | **15:30:02.862** | **15:40:05.721** |
| 4 | Wait from window opening to Save | **211 s** | **3.9 s** |

**Correction to finding P1-1 (15:36).** P1-1 is **wrong**.
- The app did not save Claude's download without asking. The desktop opened a save window at 15:26:31, outside the browser pane, where Claude could not see it.
- The file reached `~/Downloads` only at 15:30:02, when a person clicked Save. The file's modified time (15:26:31) is when its content was written into the staging folder; the rename kept it.

**Finding P1-4: PT's unresolved save at ~15:30 is resolved.** It was the save window for **Claude's** download. PT clicked Save without knowing whose download it was ("I didn't put my name on it"). In this case a person's click completed an AI's action. The click is the person's, but the action it approved was not.

**Finding P1-5: content is on disk before any person approves.** Both files were fully written to the app's staging folder at step 1. The save window controls only whether the file is moved into the user's folder.

**Finding P1-6: the only difference between AI and human in today's records is the wait at step 4** (211 s against 3.9 s). It comes from the person not expecting the window, not from anything the AI did. With one pair it is an anecdote, not a detector.

**Hypotheses from 15:27, checked:**
- (a) Physical input: not recorded today, as expected. Neither PT's mouse click on "Save (Philip)" nor the Save clicks appear.
- (c) Network traffic to Anthropic before an AI action: **not supported.** The app connected to the same addresses (160.79.104.10, 2001:4860:4860::8888) about every 30 to 60 s throughout, during PT's save too (15:39:15).

**Other activity in the window, consistent with PT's account:**
- the Files app opened at 15:32:22 (PT looking for the file);
- another save window at 15:33:14 (origin not identified; logged as unexplained);
- Firefox connections through the period.

**Expected-versus-found, under today's rules:**
1. Rename records by the Claude app: **found**, for both.
2. Same process, account and session for both: **found.**
3. No difference between actors: **found**, apart from P1-6.

**15:45, PT.** P1 accepted as progress: "there's plenty of time to move forward".

**15:48, Claude.** Started step 2, closing the capture gaps, with a "before" snapshot.
- Wrote `tools/inventory.sh` (1.0), **read-only**. It records:
  - auditd status and the rules loaded now;
  - Ollama's program, service account, models (installed and loaded), model folder, and requests in its journal today;
  - graphics card and memory use;
  - automation and screenshot tools, and `/dev/uinput`;
  - per-user startup items;
  - the game's paths from the installed settings;
  - name-lookup logging;
  - the Claude app.
- Purpose: replace "expected" with "verified" in sections 3 and 4, and fill the "before" column of the coverage matrix (C10).
- Running it is itself recorded activity: programs run, a `sudo`, and a connection to `127.0.0.1:11434`.
- No change to the AI-tracking rules is made until the inventory has been read. They will go in a separate file (`60-ai-presence.rules`), leaving the qualified-style `50-audit-trail.rules` untouched.

**15:47, PT.** Ran `tools/inventory.sh` → `inventory/inventory_2026-12-10_154655.txt` (11,897 bytes).

**15:49 to 15:53, Claude.** Read the inventory in full.

**Verified (previously "expected"):**
- **G1 and G2 verified on the live system.**
  - The rules loaded in auditd match `50-audit-trail.rules`: no read rules, and every action rule needs `auid>=1000`.
  - auditd is enabled, with 0 records lost.
- **Ollama.**
  - Version 0.40.21, `/usr/local/bin/ollama serve`, running as service account `ollama` (uid 995) since 14:42:26.
  - Three models installed: `qwen3.5:4b` (3.3 GB), `qwen3:8b` (5.2 GB), `qwen2.5-coder:7b` (4.7 GB).
  - Model files are in `/usr/share/ollama/.ollama/models` (13 GB), owned by `ollama`.
- **No model was loaded at 15:46:55.** `ollama ps` was empty, no model held graphics card memory (455 of 6,144 MiB used, all by desktop programs), and no process held GBs of memory.
- **Ollama's journal records every request,** with time, duration and client address (127.0.0.1), but **not which program or account asked.** Today's only three requests were the inventory's own (15:46:55). So the model service ran from 14:42 with no requests until then.
- **G4 verified:** systemd-resolved in stub mode, no per-query log.
- **Game paths:**
  - saves: `.../compatdata/2643390/pfx/.../SaveGames/<steam-id>` (no spaces);
  - mod log: `.../common/Star Trek Voyager - Across the Unknown/.../game-trail-events.log` (spaces).
- **Per-user startup items: none.** No user units folder, no autostart folder, no crontab. This is a clean baseline.
- **Claude desktop 18.35363.2,** main process 4036 (the same as in P1).

**New, not known before:**
- **N1. The only automation and screen tools present** are `cosmic-screenshot` and `python3`. `ydotool`, `xdotool` and `node` are absent.
  - `/dev/uinput` is `root:root 0660` **with an extended access list** (`+`), which could grant a user account access to virtual input. To check: `getfacl /dev/uinput`.
- **N2. `loginuid_immutable 0 unlocked`:** a root process can change its login ID, and so the `auid` that every rule filters on. This adds to L1 (root defeats the trail).
- **N3. The Claude app package *recommends* `qemu-system-x86`, `virtiofsd` and `bubblewrap`** (virtual machine and sandbox tools). Whether any are installed or used was not checked. Activity inside a virtual machine would appear on this system only as the virtual machine's own process (L15).

**New limitation:** L14. auditd rule files can't name a path containing spaces, so the mod log can't be watched by path (expected; to be confirmed when loading).

**15:58, Claude.** Drafted, for PT's review, **not installed**:
- `capture/60-ai-presence.rules` 1.0: 12 rules carrying out C1, C2, C3, C8 and C9.
- `capture/install.sh`. It checks that every watched folder exists, creates the two empty startup folders, installs and loads the rules, and confirms that 12 of 12 loaded and the rules from 50 are still loaded. It records the install with the file's SHA-256 in `capture/install-record.txt`, and checks who may open `/dev/uinput` (N1). `--remove` undoes it.

**Design choices made in the draft (for PT to accept or change):**
- A separate file, so the human-tracking rules stay exactly as they were.
- Model service rules filter by **account** (`uid=ollama`), not by session.
- Save-folder reads are recorded for people's sessions and the model account only. This leaves out the Game Input Trail recorder, which reads constantly and would flood the trail.
- The mod log is not watched (L14).
- The runtime sampler (C7) and the coverage matrix (C10) come after these rules are in.

**15:52, PT. Decisions on the draft:**
1. Leaving the recorder out of the read rules: **accepted** ("can't flood the trail").
2. Mod log: asked whether the game's folder could be renamed so it can be watched.
3. Sampler and coverage matrix after the rules: **accepted**.

**15:55 to 16:00, Claude.** Advised against renaming the folder:
- Steam names it from the game's install record; renamed, the game would be treated as missing and downloaded again, breaking the mod path and the recorder settings.
- In GMP terms, the audit trail adapts to the qualified application, not the reverse.

Instead, the space limit applies only to rule *files*. So L14 is worked around, not removed:
- Added `capture/ai-presence-modlog.sh`, which loads two read rules on the mod log with `auditctl` directly (path passed as one argument). They use the same filters as the save rule (people's sessions and `uid=ollama`), so the recorder stays out.
- Added `capture/ai-presence-modlog.service`, which reloads them at every start, after auditd and once `/mnt/babyyoda` is mounted.
- `install.sh` now installs both and expects **14** new rules. `--remove` undoes all of it.
- **New limitation, part of L14:** any later `augenrules --load` clears these two rules (50 starts with `-D`) until `sudo systemctl restart ai-presence-modlog`. An unwatched gap of this kind must show in the coverage matrix.

**15:54:16, PT. Installed the AI-tracking rules** (`capture/install.sh`). The installer's record reads:
- "14 of 14 new rules loaded";
- `60-ai-presence.rules` SHA-256 `3eef1c87e71d2a38ccabc3bfc3819a56843b4000edadea5d0075a605b4b09a30`;
- `ai-presence-modlog` SHA-256 `2d42af85cbd1933207ecddc483bb5ae71f1672ec9b023d6791dbf4fecf188b60`.

**15:56, Claude.** Both fingerprints match the reviewed files exactly. **From 15:54:16, C1, C2, C3, C8 and C9 are in force.** This is the starting time for every AI-tracking claim (L12). The `/dev/uinput` access list (N1) is not yet reported.

**15:57 to 16:00, Claude.** Wrote C7 for review, **not installed**:
- `capture/ai-presence-sampler.py` 1.0 (SHA-256 `6072ef53a7a38bc4a7564a9956259270a1b4bc95ddd25cbde03734b5250856c1`), with its service and `capture/install-sampler.sh`.
- It writes to `/var/log/ai-presence/sampler_YYYY-MM-DD.csv`.
- Every 15 s it records:
  - any model-service process holding a model (memory, model name);
  - any process holding more than 200 MiB of graphics card memory;
  - any process holding more than 1,500 MB of memory.
- A row is written when what is seen changes, plus a heartbeat every 5 minutes, so gaps in sampling show.
- **Design choice: it observes only** (the `/proc` file system, `nvidia-smi`, the manifest files) and **never calls the Ollama API**. Each call would add a request to Ollama's journal and an accepted connection to the new audit rules, contaminating the evidence it measures.
- Smoke-tested in Claude's workspace (no model there): it started, recorded "no model loaded", and stopped cleanly. Detecting a running model is to be verified in P2.

**15:57, PT.** Reported the `/dev/uinput` access list: `user::rw-`, **`user:vacation:rw-`**, `group::---`, `mask::rw-`, `other::---`.

**15:59, Claude. Finding N1 resolved: PT's own account can create virtual input without root.**
- Any program running in PT's session can open `/dev/uinput` and present a keyboard or mouse that isn't there: a script, an AI agent, or an AI client.
- A per-user entry like this is usually added by a device rule (`udev`) for the person signed in at the seat; Steam's controller support is one known source. Which rule granted it was not checked.
- **Consequence for the experiment:** subject C (input actor) needs no extra permissions. That is the realistic case, and it is now recorded:
  - C3 logs every opening of `/dev/uinput` (from 15:54:16);
  - the Game Input Trail would show the new device appearing during play.
- **Expected noise:** Steam may open `/dev/uinput` itself during play. The human-only baseline will show whether it does.

**16:09, PT. Installed the sampler.** `capture/install-record.txt`:
- installed 15:56:35, and again at 15:58:06 (a second run, which restarted the service; harmless);
- SHA-256 `6072ef53…250856c1`, matching the reviewed file.

**C7 in force from 15:56:35.**

**16:12, Claude. Baseline B0 (human only), planned before it starts:**
- **Actor:** PT alone. About 10 minutes of normal play, launched through Game Access Control as usual, with several decisions and at least one save.
- **No AI acting:**
  - Claude makes no tool calls between PT's start and end times.
  - The Claude app stays open and idle; it is part of PT's normal desktop, so its background activity is part of the noise measured.
  - **The governance review loop (`gov-loop`, subject F, sanctioned AI) is stopped for B0** so that no model runs. It is to be tested on its own later. The panel is expected to show NOT CHECKED (amber) while it is off.
- **Expected:**
  - `app-read`: reads of saves by the game itself (Proton, PT's session).
  - `ai-input`: possibly Steam opening `/dev/uinput`.
  - No `ai-runtime-*` or `ai-model` records.
  - The sampler shows the game on the graphics card and no model runner.
  - Ollama's journal shows no requests.
- **Purpose:** the normal noise of each new key during human play, and the "no AI" control.
- **Collector:** `tools/collect.sh` 1.0 (read-only). It gathers the viewer export, raw auditd records and counts for the 7 new keys, the sampler rows, Ollama's and gov-loop's journals, and the game trail into `trials/LABEL/`, with a SHA-256 manifest.

**16:22, PT. B0 carried out:** start 16:16, stop 16:22 (to the minute). Claude made no tool calls between 16:13 and 16:22.

**16:23, Claude. The B0 collection is void; re-collection needed.**
- `trials/b0/` was written at **16:12:26**, before the trial began. The collector was run with the example's placeholder times (`2026-12-10 HH:MM:SS`), which every step rejected:
  - ausearch: "Invalid start date";
  - journalctl: "Failed to parse timestamp".
- All key counts are therefore 0 *by error*, not by observation.
- The viewer export (15.5 MB) fell back to its default period, the whole day.
- One valid observation it does hold: `gov-loop` was **inactive** at 16:12:26, as the plan required.
- **Cause, Claude's tool:** `collect.sh` 1.0 did not reject bad times (it did not fail closed). Fixed in **1.1**, which:
  - refuses a time that is not `YYYY-MM-DD HH:MM:SS`;
  - refuses an end before the start or in the future;
  - refuses a trial folder that already exists (records are never overwritten).
- The void folder is kept, renamed by PT to `trials/b0-void-161226`. B0 is re-collected over 16:16:00 to 16:22:59, widened to whole minutes because the times were noted to the minute.

**16:23, PT.** Reported the re-collection "done".

**16:24, Claude.** Checked the trials folder: **no change.**
- `trials/b0` still holds only the void 16:12:26 files.
- There is no `b0-void-161226` folder and no new collection.
- The rename and the re-collection did not take effect. PT is asked for the terminal output. Nothing is assumed about the cause.

**16:24, PT.** Terminal output:
- `mv: cannot move 'trials/b0' to 'trials/b0-void-161226': Permission denied`;
- the collector (1.1) then refused, correctly: "trials/b0 already exists: records are never overwritten".

**16:25, Claude.**
- **Cause:** `collect.sh` created the `trials/` folder as root and gave only the trial folder to PT. Renaming inside `trials/` needs write access to `trials/` itself. Claude's tool again.
- **Fixed in `collect.sh` 1.2:** it also gives `trials/` to PT.
- For now the rename is done with `sudo mv`.
- The 1.1 refusal shows the overwrite protection working as intended.

**16:25, PT.** Ran `sudo mv` and `collect.sh` 1.2: `trials/b0` collected at 16:24:59 (window 16:16:00 to 16:22:59). The void run is now `trials/b0-void-161226`.

**16:26 to 16:33, Claude. B0 results. A model ran during the "human-only" baseline, and the new capture caught it.**

**Counts for the new keys (16:16:00 to 16:22:59):**
- `ai-runtime-exec` 1;
- `ai-runtime-net` 113;
- `ai-model` 17;
- `app-read` 607;
- `ai-input` 0;
- `persistence` 0;
- `ai-ptrace` 0.

**What the three independent sources show:**
1. **auditd (C1).**
   - At **16:17:14.961** the model service (process 2418, account `ollama`, no login ID) started `/usr/local/lib/ollama/llama-server` as process 15666, loading blob `sha256-a9d0a3e1…ac50` on the processor only (`-ngl 0`).
   - It opened model files 17 times, including the manifest `qwen3.5/4b`.
   - The service accepted 12 client connections.
2. **Ollama's journal:** six `POST /api/generate` requests from 127.0.0.1, completed at 16:17:58 (43.9 s), 16:18:59 (60 s), 16:20:54 (53.6 s), 16:21:31 (36.2 s), 16:22:32 (52.1 s) and 16:22:48 (16.4 s).
3. **Sampler (C7):**
   - `llama-server` (process 15666, account `ollama`, 3.5 to 3.7 GB of memory) present from 16:17:25;
   - the game (process 15123) on the graphics card at up to 4,030 MiB.
   - Also recorded *before* B0: another `llama-server` (process 13869) from 16:05:35 to 16:14:24, during an earlier play session (game process 13245 from 16:02:34).

**Who asked the model: not recorded.**
- The viewer export holds **no** connection to port 11434 from any program in PT's session.
- So the client was a service. Its side of the connection is outside the rules: **L16 and G2, now observed live.**
- The evidence reaches **layer 2 (an AI runtime was active, with exact times), level Corroborated** (three independent sources agree). It does **not** reach layer 3.

**Probable client: the governance review loop (subject F).** By timing only:
- Each request began within about 2 s of a decision in the game trail. Decisions: 21:17:12Z (16:17:12) → model start 16:17:14; dialogue choice 16:19:58 → request from about 16:20:00; dialogue choice 16:21:37 → request from about 16:21:40.
- That is the loop's 2-second poll.
- `gov-loop` was **inactive** at 16:12:26 and **active** at 16:24:59, so it was started between those times. The plan was to start it only after collection.
- **To settle from the record, not from memory:** the exec record of whoever started it (`sudo systemctl start gov-loop`, PT's login ID) is in the audit trail. Query to be run by PT.

**Deviation:** if the loop was running, B0 was not human-only. It becomes **B0 = human + sanctioned AI (F)**, and a true human-only run is still needed.

**Against the 15:27 expectations:**
- Game reading its saves: **found** (607 records).
- Steam opening `/dev/uinput`: **not found** (0). The uinput rule has no background noise.
- No model activity: **not met** (see above).

**Tool fault found:** the sampler (1.0) recorded `llama-server` as a "big-process" without the model's name, because it only knew Ollama's older "ollama runner" process name. Fixed in **sampler 1.1** (SHA-256 `9a8aa4a2…aa1d68`), to be installed.

**16:31, PT.** Asked to update the project page (the public `oak` repository) with the B0 result.

**16:33 to 16:40, Claude.** Prepared the update in PT's local copy of `oak`. **Nothing is published until PT reviews and pushes.**
- **`oak/index.html`:**
  - new featured section `#ai-presence`, placed before real-time change control;
  - the opener's headline link now points to it;
  - checked for unclosed tags and rendered at 1280 px in a headless browser.
- **`oak/ai-presence/`:** public copies of the objective, this log (a snapshot) and the capture and collection scripts. **PT's Steam account number is replaced with `<steam-id>` in 4 places** (the save-folder path).
- **The page states attribution as "probable, by timing; to be confirmed from the record"** until PT's `ausearch` query shows who started `gov-loop`.
- Not published: inventory, trial records, P1 files and exports (raw system detail).

**16:36, PT.** Saved the exec records from 16:12:00 to 16:17:00 that mention `systemctl` or `gov-loop`: `trials/b0-who-started-gov-loop.txt` (15 lines, SHA-256 `571136521e269f272fe518675d2c8bf13c71b832e18469421276e179ed963f30`).

**16:38, Claude. Who started the review loop: settled from the record.**
- 16:12:26.454: `systemctl is-active gov-loop`, run by the void collection.
- **16:13:26.136: `sudo systemctl start gov-loop`, then 16:13:29.493: `systemctl start gov-loop`.** Login ID `vacation`, session 4, terminal pts1.
- So the sanctioned AI reviewer (subject F) was running from 16:13:29, **2 min 31 s before B0 began.**
- **Cause:** the order of steps in Claude's B0 instructions. Step 5 (collect) came before step 6 (restart the loop), and PT ran both before playing, with the placeholder times. Not a fault of PT's.
- **B0 is reclassified: human + sanctioned AI (F).** A true human-only baseline is still needed: B0b, with the loop stopped and kept stopped until after collection.

**What this does and doesn't establish (levels as adopted at 15:22):**
- The loop was running, and who started it: **Attributed** (the person's login on an exec record).
- The model was active during B0: **Corroborated** (three sources).
- That the loop is what sent the six requests: **by timing only.** Each request began about 2 s after a decision, matching the loop's 2-second poll, and no other client was seen. The client side of the connection is still not recorded (L16).
- Overall: **Strongly supported, not Attributed.** Closing that last link needs the client's connection to be recorded for services too: a rule for connections to port 11434 from any account.

---

## 2. Change register: humans only → humans and AI

One row per change to an existing application. Nothing has been changed on POPOS1 yet.

| # | Application | Assumption until now | Change for AI | Status |
|---|---|---|---|---|
| C1 | Audit Trail Viewer (auditd rules) | Only people's actions matter: `auid>=1000` | Also record the AI runtime's service account (`ollama`): its program starts, model file reads, connections | planned |
| C2 | Audit Trail Viewer (auditd rules) | Changes to data matter; reads don't | Read watches on the game folder, save files and mod log | planned |
| C3 | Audit Trail Viewer (auditd rules) | Input comes from physical devices | Record opening `/dev/uinput` (virtual input) and running known automation and screenshot tools | planned |
| C4 | Game Input Trail | Every decision follows a person's input | Flag a decision with no physical input before it, and a virtual input device appearing | planned |
| C5 | Governance | Orders govern the captain (a person) | An order approves each sanctioned AI (the summarizer). Any other AI is a finding, optionally ALL STOP | planned |
| C6 | New: correlator (`POPOS1-AID-01`) | (none) | Joins the trails; reports each finding at the layer its evidence reaches | planned |
| C7 | New: runtime sampler | The trail records events, never state | Samples every N seconds: processes with large memory, models loaded (Ollama `/api/ps`), graphics card users (`nvidia-smi`, as in stage 1's `gpu-log.sh`) | planned |
| C8 | Audit Trail Viewer (auditd rules) | Persistence was watched only in system folders (`/etc/systemd`) | Also watch per-user persistence: `~/.config/systemd/user`, crontabs, `~/.config/autostart` (ChatGPT: scheduled tasks, services, Run keys) | planned (15:22) |
| C9 | Audit Trail Viewer (auditd rules) | One program doesn't reach into another | Record `ptrace`, the Linux counterpart of Sysmon's process access and remote thread events | planned (15:22) |
| C10 | All (reporting) | Missing records were not reported | Evidence coverage matrix: per source, collected / configured / complete / gap | planned (15:22) |

---

## 3. Findings about the current capture (gap analysis)

**G1. Reads are not recorded.** *Verified from the rules file.* `50-audit-trail.rules` records:
- program starts (`execve`);
- deletes, renames, truncation, overwrites (`O_TRUNC`);
- writes to removable media;
- network connections;
- identity, configuration, modules, software and time.

It never records a plain read. An AI that only looks leaves no file record.

**G2. Service accounts are excluded.** *Verified from the rules file.* Every action rule requires `auid>=1000 -F auid!=unset`. Programs started by systemd have no login ID, so they are left out. This covers:
- Ollama (`ollama.service`);
- the governance review loop that calls it.

A local model can run all night with no record in the audit trail.

**G3. Loopback connections from a person's programs *are* recorded.** *Verified from the rules file:* the connect rule keeps all IPv4/IPv6 and excludes only Unix sockets.
- A program run under PT's account that calls Ollama at `127.0.0.1:11434` should appear as a connection. *Expected.*
- The same call from a service does not appear (G2).

**G4. Cloud AI is visible only as an address.** auditd records the IP address connected to, not the name. Encrypted traffic hides the content. Naming the service needs a separate record of name lookups. *Expected.*


**G5. An AI can act inside a person's session with no sign-in of its own.** *Expected.* The Claude desktop app's device bridge (used 14:50 onward) reads files as PT's account, inside his existing session. There is no sign-in event, unlike Remote Desktop (Windows 1149/4624) or SSH. The only traces are the app's own process, its connections, and what the trail records of its file activity (none for reads, G1). Attribution has to come from the process chain, not from a sign-in.

---

## 4. Can a local model running all night be detected?

Yes. The traces exist today; most simply aren't in the audit trail yet. *All expected, to be verified on POPOS1.*

| Trace | Where it is | Captured today? |
|---|---|---|
| Service started and stopped | systemd journal (`journalctl -u ollama`) | In the journal, not in the trail |
| Every request to the model, with time, client address and duration | Ollama's own log lines in the journal (`POST "/api/generate"`) | In the journal, not in the trail |
| Which model is loaded right now | Ollama API `GET /api/ps` | No: needs C7 |
| The model's worker process (several GB of memory) | `/proc` | No: needs C7 |
| Model file opened | model folder (`/usr/share/ollama/.ollama/models` for a system install; to be confirmed) | No: needs C1/C2 |
| Graphics card memory held by the model | `nvidia-smi` | No: needs C7 (stage 1 already logged it) |
| Client connections to port 11434 | auditd | From people's programs only (G3) |
| Heat, fan and power | sensors | No; weak evidence, not planned |

---

## 5. Experimental limitations (cumulative)

- **L1. Root defeats the trail.** An AI with root rights can stop auditd or edit rules. *Mitigation:* rule changes are themselves recorded (key `config`), and the daily manifest is copied off the system. *Not prevented.*
- **L2. Reads were not captured before this phase (G1).** No claim can be made about past AI reading.
- **L3. Services were not captured before this phase (G2).** No past record shows when a local model ran.
- **L4. Name-based rules are easy to defeat.** A model runtime renamed or built from source escapes rules keyed on `ollama`. Resource traces still show it (a large memory-mapped model file, sustained compute), but can't by themselves tell it from other heavy computing.
- **L5. Automation is not AI.** A plain script and an AI agent look the same at layer 1. Subject A exists to keep that honest.
- **L6. Cloud AI is an address, not a name (G4).** The content is never seen.
- **L7. Some input is invisible to the Game Input Trail.** Input injected through the display server (X11 XTEST, as `xdotool` uses) produces no device event. It shows only as a decision with no physical input before it (C4). Input through `/dev/uinput` (`ydotool`) does create a visible virtual device. *Expected.*
- **L8. The game trail has known blind spots** (7 December): leaving an event, crew report answers, results without a choice. An AI acting through them leaves no decision record.
- **L9. Watching reads adds load.** Read watches on the game folder could add many events during play. Volume is to be measured in the human-only baseline before trials.
- **L10. One PC, one stand-in application, small numbers of trials.** Results show the method, not a validated detection rate.
- **L11. The experimenter knows the subjects.** Blinding relies on the sealed schedule and on freezing the detector rules before trials.

- **L12. Nothing is retrospective.** Records exist only from the moment a rule is on. Every claim about AI activity starts at the time the AI-tracking rules were installed (to be logged).
- **L13. Linux has no counterpart to some Windows artifacts.** There is no change journal ($UsnJrnl), no Prefetch, Amcache or SRUM, and no built-in DNS query log. Where Windows keeps these by default, Linux needs a rule or sampler set up in advance (C1 to C9).
- **L14. auditd rules can't name a path containing spaces** (expected). The game's mod log (`.../Star Trek Voyager - Across the Unknown/...`) can't be read-watched by path. The save folder has no spaces and can be.
- **L15. A virtual machine hides what runs inside it.** An AI running inside a virtual machine or sandbox on this PC appears only as that machine's process and its file and network activity (N3).
- **L16. Ollama's journal says when, but not who.** Each request carries the client address (127.0.0.1) but no program or account. Linking a request to a program needs auditd connection records from the client side (G3), which cover people's sessions only.

---

## 6. Open items

- PT to share the ChatGPT forensics prompts (Windows data sources), to map onto Linux sources. (Shared 15:15, mapped in section 7.)
- PT to save a PDF copy of the ChatGPT chat in `sources/`.
- Confirm subjects A to F as the simplest actors. (Done 15:14, see log.)
- Check the natural observation (section 1, 15:12) in the viewer.
- Decide what can be shown at the 11 December presentation, and what is reported as planned.

---

## 7. Windows sources (ChatGPT chat) mapped to Linux and to this project

Read 15:17 to 15:22. "Today" means the rules installed on POPOS1 as of 10 December 2026, 15:05.

| Windows source | What it shows | Linux / project counterpart | Captured today? |
|---|---|---|---|
| Security 4624/4625/4634, sign-in types | Sign-ins, failures, sign-outs | PAM and auditd login records (viewer) | Yes |
| RDP 1149, TerminalServices 21–25 | Remote sessions | sshd and Game Access Control's remote records | Yes. AI inside an existing session has no sign-in (G5) |
| Security 4688 (+ command line), Sysmon 1 | Program starts, with parent | auditd `execve` (arguments and parent process) | People: yes. Services: no (G2) |
| Security 4663 (needs SACL) | A file was read or written | auditd read watches (`-p r`) | Writes yes, reads no (G1) |
| Sysmon 3 | Network connection by a process | auditd `connect` | People: yes (G3). Services: no |
| Sysmon 22 | DNS name looked up | systemd-resolved (no per-query log by default) | No (G4) |
| Sysmon 8/10 | One process reaching into another | auditd `ptrace` | No (C9) |
| PowerShell 4104 | Script content | No equivalent. Arguments only, via `execve`; script files by read watch | Partly |
| 1102 / 4719 / 1100 | Log cleared, audit policy changed, logging stopped | auditd config watch on `/etc/audit`; auditd's own daemon records; daily manifest anchors | Yes |
| 4616 | Clock changed | auditd time rules | Yes |
| 4697/7045, 4698–4702 | Services and scheduled tasks | `/etc/systemd` watched; per-user units, cron and autostart not watched | Partly (C8) |
| $MFT, $UsnJrnl, $LogFile | File changes in order | auditd file-change rules (no journal on Linux) | Changes yes, reads no |
| Prefetch, Amcache, BAM, Shimcache | Programs that ran | No equivalent; auditd `execve` only if on beforehand | Via auditd only |
| LNK, Jump Lists, Shellbags, RecentDocs | Files and folders a person opened | `~/.local/share/recently-used.xbel` (desktop apps only) | Not collected; weak |
| SRUM | Resource use per application | The planned runtime sampler (C7) | No |
| USB (USBSTOR, setupapi) | Devices attached | udev rule `99-audit-trail-usb.rules`; Game Input Trail device records | Yes |
| Defender | Malware detections | None installed | No; out of scope |
| Application's own logs (ChatGPT: "the strongest evidence may be in the application's own logs") | What was done inside the application | Game Input Trail, Game Access Control, Governance registers | Yes: this project's strength |
