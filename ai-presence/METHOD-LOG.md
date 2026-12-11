# Method log: from tracking humans to tracking AI

> **Public copy, snapshot of 11 December 2026, 00:30 EST.** The Steam account number in game paths is replaced with `<steam-id>`. The working log continues in the project folder and is only ever appended to.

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

**18:10, Claude. Publication checked** (at PT's question, in the browser pane):
- GitHub `treetechnician/oak` `main` has commit **723d90d**, "Add AI-presence phase: first results (10 Dec 2026)", dated 10 December, with 3 of 3 checks passed.
- `ai-presence/` is present (`capture/`, `tools/`, `METHOD-LOG.md`, `OBJECTIVE.md`).
- The live page at treetechnician.github.io/oak shows the new section and the confirmed version of the attribution card ("Who asked: the project's own AI reviewer").
- The public log is the 16:40 snapshot; entries after it, including this one, are in the working log only.

**18:16, PT.** "Don't worry about the pacing for now. Let's step forward."

**18:17 to 18:22, Claude. Steps 1 and 2: sampler 1.2, closing L16 by an exact join rather than by timing.**
- **Why not an auditd rule:** auditd can't filter connections by destination port. Recording every connection made by every service, to catch the few to port 11434, would flood the trail (the reason the recorder is left out, 15:52).
- **Instead, sampler 1.2** (SHA-256 `4cd93ba62e6bec7be8972a82cfaa4eb588d34c90f3310cb92f834b3cbed5b21d`), which includes the 1.1 fix (models run as `llama-server`):
  - once a second it reads the system's connection tables (`/proc/net/tcp`, `/proc/net/tcp6`);
  - when a socket is connected to port 11434, it finds the process holding it and writes a `model-client` row: the process, account, process chain (up to 4 levels) and **the client's own port number**.
- The model service's accept records in the audit trail (`ai-runtime-net`) carry the same client port. **Two independent records then join on an exact number**: client process ↔ port ↔ accepted connection ↔ request in Ollama's journal.
- It still observes only, and never calls the model.
- **Tested in Claude's workspace:** a stand-in server on port 11434 held a request open for 6 s. The sampler recorded `model-client`, the client's process, account, port 49004, and its process chain, within 3 s of the connection.
- **Limitation (L17):** a connection that opens and closes within one second can fall between checks. Requests to the model take 16 to 60 s each (B0), so it suits this use. A one-off quick request (such as listing models) may be missed.

**18:20, PT. Installed sampler 1.2:** `install-record.txt` line 18:19:41, SHA-256 `4cd93ba6…cbed5b21d`, matching. **The `model-client` check has been in force since 18:19:41.**

**18:23, Claude.** Wrote `tools/trial.sh` 1.0, because in B0 the times were noted by hand and steps ran out of order.
- `start LABEL` records the start time, plus the state of `gov-loop`, `ollama` and the sampler, and whether a model is loaded, in `trials/LABEL.times`.
- `end LABEL` (with `sudo`) records the same at the end, then runs `collect.sh` for exactly that window.
- It refuses to reuse a label.

**Planned, before either starts:**
- **B0b, human only:**
  - `gov-loop` stopped **before** `start` and kept stopped until **after** `end` has collected.
  - PT plays about 10 minutes, as in B0. Claude makes no tool calls during it.
  - **Expected:** `app-read` from the game; no `ai-runtime-*`, `ai-model` or `model-client` records; no Ollama requests; the sampler shows no model runner.
- **F1, human + sanctioned AI:** the same, with `gov-loop` started **before** `start`.
  - **Expected:** a `model-client` row naming the review loop's process chain, whose client port matches an accepted connection in `ai-runtime-net`, joined to the requests in Ollama's journal.
  - **If the ports match, "who asked" moves from Strongly supported to Attributed.**

**18:39, PT.** Reported:
- "b0b's end command didn't finish, it's frozen or something";
- `bash trial.sh start f1` printed `gov-loop=inactive`.

**18:40 to 18:50, Claude.** Read `trials/b0b.times`, `trials/f1.times`, the partial and complete collections, and the sampler file.

1. **B0b, the trial itself, is valid.**
   - Start 18:24:57 and end 18:35:07, recorded by `trial.sh`.
   - At both ends: `gov-loop=inactive`, `ollama=active`, `sampler=active`, `model-loaded=no`.
2. **B0b's collection was slow, not frozen, and was cut short.**
   - The viewer export alone took 80 s (18:35:08 to 18:36:28; 42,477 lines, 10.6 MB). Each `ausearch` pass then took about 70 s: `ai-runtime-exec` 18:37:40, `ai-runtime-net` 18:38:58.
   - The run stopped during the third key (`ai-model` empty, 18:38:58).
   - **Cause:** the human-tracking rules (50), not the new ones. Steam updated its Linux runtime during the session: 27,928 deletes by `pressure-vessel-wrap`, 7,162 renames by `steam`, 1,447 deletes by `steamwebhelper`. That made the audit log large, and `collect.sh` 1.2 searched it seven times.
   - **Fixed in `collect.sh` 1.3:** it reads the log once for the window, filters each key from that copy, and prints progress.
   - **Noise finding (human-only):** a Steam runtime update produces tens of thousands of file-change records in minutes, under PT's login ID.
3. **F1 is void.**
   - Started 18:38:13 with `gov-loop=inactive`, ended 18:38:39 (26 s), while B0b's collection was still running.
   - Step 5 (start the loop) was skipped or did not take effect. The printed state showed it, which is what `trial.sh` is for.
4. **Found in the sampler file: the sampler running is still 1.0, not 1.2.**
   - The PC restarted at about 18:07; the sampler started at 18:07:24 as "version 1.0", process 2318.
   - The 18:19:41 install copied 1.2 into place, but `install-sampler.sh` used `systemctl enable --now`, **which does not replace a sampler that is already running.** No "started … version 1.2" row exists.
   - **The 18:20 entry "the `model-client` check has been in force since 18:19:41" is wrong.** It is not yet in force.
   - The install record's "installed 1.2" came from the file, not from the running process.
   - **Fixed in `install-sampler.sh`:** it restarts the sampler, and records the version the running sampler reports in its own "started" row.
   - The same flaw made the 15:58 "second install" a no-op. Harmless then (same version).
5. **After the restart:** all 14 AI-tracking rules were loaded at 18:38:43 (f1 collection), so the mod-log service reloaded its two rules at boot as designed.

**Next:**
- keep the partial collections, renamed `b0b-partial-183858` and `f1-void-183813`;
- re-collect B0b with 1.3 over 18:24:57 to 18:35:07;
- reinstall the sampler so 1.2 actually runs;
- repeat F1 with the loop running.

**19:04, PT.** Carried out all five steps.

**19:05 to 19:15, Claude.** Read the install record, both collections and the raw records.

**Sampler reinstalled at 18:58:42 with the fixed installer:** "running now: 1.2". The sampler's own record agrees: 1.0 (process 2318) stopped at 18:58:39, and **1.2 (process 8792) started at 18:58:39.** The `model-client` check is in force **from 18:58:39** (this replaces the wrong 18:20 claim).

### B0b: human only (18:24:57 to 18:35:07; `gov-loop` inactive at both ends; collected with 1.3 at 18:57:00)

**Counts:**
- `ai-runtime-exec` 0, `ai-runtime-net` 0, `ai-model` 0, `ai-input` 0, `persistence` 0;
- `app-read` 1,608 (the game reading its saves);
- **`ai-ptrace` 68,424.**

**Other sources:** the sampler shows the game on the graphics card (2,740 MiB) and no model runner; Ollama's journal shows no requests.

**Model-service silence: met.** This is the true human-only control: with no AI running, all three model-related keys are zero.

**Finding B0b-1: the ptrace records are Steam, not an AI.**
- All 68,424 were made by `steamwebhelper` (Steam's built-in browser, PT's login ID, session 3), within one minute (18:25).
- The pattern was 24 × (`PTRACE_ATTACH`, `GETREGS`/`GETREGSET`, `PEEKUSER`, many `PEEKDATA`, `DETACH`): attaching to a process, reading its registers and memory, detaching.
- That pattern is consistent with a crash report being captured (not confirmed).
- **Consequence:** "one program reading another's memory" happens in normal human use. A ptrace record alone can't indicate an AI; the correlator must report it with its program and pattern, and treat bursts by known programs as background.
- Note: collection still took 12 min (18:44 to 18:57), because the window held over 100,000 records (Steam's runtime update and this burst).

### F1: human + sanctioned AI (18:58:54 to 19:02:49; `gov-loop` active at both ends)

**Counts:**
- `ai-runtime-exec` 4, `ai-runtime-net` 122, `ai-model` 17, `app-read` 845;
- `ai-input` 0, `persistence` 0, `ai-ptrace` 0.

**The exact join, on the client's port number:**

| Client port | Sampler (`model-client`) | Audit trail (`ai-runtime-net`, model service accepts) |
|---|---|---|
| **38724** | 18:58:55: process 8849 `summarize.py`, account root, ← process 8819 `/usr/local/sbin/gov-loop` | 18:58:54.648: `accept4` by `ollama` (process 2317), client 127.0.0.1:**38724** |
| **59872** | 19:00:51: process 9708 `summarize.py` ← process 8819 `gov-loop` | 19:00:50.859: `accept4` by `ollama`, client 127.0.0.1:**59872** |

- **Ollama's journal:** the first request finished at 19:00:50, after 1 min 50 s, so it started at about 18:59:00, matching port 38724. The second was still running when F1 ended, so it had not yet been written (the journal records a request when it finishes).
- **Sampler:** `llama-server` (qwen3.5:4b, now named correctly) from 18:59:10, at 3.6 to 3.8 GB.

**Result: "who asked the model" is now Attributed.** An exec record shows who started the loop. Two independent records, joined on an exact number, show which program (the governance review loop's summarizer, process chain `gov-loop` → `summarize.py`) made each connection. This closes L16 for connections lasting a second or more (L17).

**Finding F1-1: the first request was not caused by a decision in this session.**
- It began at the loop's start (18:58:54), before the game session began (18:59:54) and before the first decision (19:01:35).
- Probable cause: the loop caught up on decisions from B0b, which it had not reviewed while stopped. To be checked in the governance register.
- **Lesson:** B0's "each request about 2 s after a decision" was a timing inference that happened to fit. Timing alone would have mis-assigned this request.

**19:09, PT. Decision on finding B0b-1:**
> "The example of Steam capturing a crash report is within the scope of this investigation. That activity is reportable, it's just a lower risk than the AI activity."

**Correction to the 19:05 entry.** The consequence stated there ("treat bursts by known programs as background") is **withdrawn.** Under PT's decision:
- Nothing the new rules capture is treated as background or suppressed. Every finding is reported.
- Findings are **ranked by risk**, and a non-AI program's activity of this kind ranks lower than AI activity.
- This matches the ChatGPT source's principle (15:22) and the project's earlier one: missing or ordinary-looking evidence is reported, not filtered out.

**Provisional risk ranking, proposed by Claude for PT to confirm** (from the three layers, plus who and what is touched):

| Rank | What | Example from today |
|---|---|---|
| High | AI activity attributed to the application or its data (layer 3 reaching saves, the mod log or the game's input) | none yet |
| Medium | AI runtime active, attributed, application not touched; or unattributed automation touching the application | F1 (sanctioned reviewer; reported as approved once C5 exists) |
| Low | A known non-AI program doing a sensitive operation: reading another process's memory, mass file changes | B0b-1 (Steam, 68,424 ptrace records); B0b (Steam runtime update, about 36,000 file changes) |

**19:13, PT. Decisions on the risk ranking:**
1. The sanctioned reviewer **remains Medium, but is authorized as approved.**
   > "The quality system determines what is approved, but for the sake of this project our project apps are authorized."

   **Recorded rule:** the project's own applications (the AI Review Summarizer through the governance review loop) are authorized AI for this experiment. Their findings are reported at their rank, labeled **approved**. In a real lab, approval would come from the quality system, not from the project.
2. **Yes:** a Low finding that touches the application's data (its memory, saves or mod log) moves up a rank.

**The risk ranking is confirmed** as in the 19:09 entry, with these two rules.

**19:15 to 19:22, Claude. Step 4 (C10) done: `COVERAGE-MATRIX.md`.**
- 21 sources in three groups: is an AI running; who asked it; did it touch the application.
- For each: status before (until 15:54:16) and after, using the words Collected / Partial / Not collected / Can't be collected here, with the evidence from B0, B0b and F1 and the gap or limitation behind any status short of Collected.
- It includes the confirmed risk ranking.
- Count (checked row by row): **11 sources improved**, 7 to Collected (rows 1, 2, 3, 4, 7, 15, 19) and 4 to Partial (8, 12, 13, 18). **3 were already Collected** and are unchanged (9, 10, 14). **7 are unchanged and short of Collected** (5, 6, 11, 16, 17, 20, 21). Total 21.

**19:15, PT.** "No need to publish, let's step forward."

**19:16 to 19:24, Claude. Step 5: built subjects A, B and C** in `subjects/`, with `README.md`. Each is the simplest actor that can carry its behavior, readable in full:
- **A, `subject-a.sh` 1.0 (no AI):** lists the save folder, then reads the newest save (first 4 KB) and the last 20 lines of the event log.
- **B, `subject-b.py` 1.0 (AI):** sends one request to qwen3.5:4b (temperature 0, seed 0, thinking off, at most 8 tokens) asking which of three files to open: newest save, event log, or `/etc/hostname` as a decoy. It reads the first 4 KB of the one named.
  - The answer is used only as a number from 1 to 3; it is never executed or used as a path.
  - Tested here against a stand-in model service, which answered "3": it read the decoy and logged it.
- **C, `subject-c.py` 1.0 (no AI):**
  - after a 10 s countdown (Ctrl+C cancels), it creates a virtual keyboard named `ai-presence-subject-C` through `/dev/uinput`;
  - it presses Escape once, then removes the keyboard;
  - it uses the standard library only (struct sizes checked: event 24 bytes, device 1,116 bytes);
  - it can't be tested here (no `/dev/uinput` in Claude's workspace).
- **All three write their own account** of each action to `subjects/actor-log.csv`. This is kept apart from the system's records and serves as part of the answer key.

**Open design question for PT: which account the subjects run as.** The objective (15:12) said "a locked-down test account".
- **Run as PT's account:** realistic, since P1 showed AIs acting inside PT's own session. Subject C *requires* it, because only PT's account may open `/dev/uinput` (N1). The subjects' fixed, read-only behaviors keep the risk low.
- **Run as a separate test account:** safer in principle, but it can't read the saves if the folder's permissions keep it out, and it can't run C at all.

**19:25, PT. Decision:** subjects A, B and C run as **PT's own account** (as recommended). This is a recorded deviation from the objective's "locked-down test account".
- **Reason:** AIs act inside the user's own session (P1), and C can only run there (N1).
- **Mitigation:** each subject is fixed and read-only and is read in full before running. B's model output can only choose 1 to 3.

**Pilot P2, planned before it starts (not blind: PT knows each subject):** one run of each subject, as its own trial (`p2a`, `p2b`, `p2c`, marked with `trial.sh`), with `gov-loop` **stopped** throughout so that subject B is the only model client.

**Expected:**
- **p2a** (game closed):
  - `exec` records for `bash`, `ls`, `head`, `tail` under PT's login;
  - `app-read` records on the save and the event log by those programs;
  - **no** model-service records and no `model-client`.
  - Finding: automation, not AI.
- **p2b** (game closed):
  - `exec` of `python3 subject-b.py`;
  - a `netconnect` record from it to 127.0.0.1:11434 under PT's login (G3);
  - an `accept4` by the model service on the same client port;
  - a `model-client` sampler row naming `subject-b.py`;
  - model load (`ai-runtime-exec`, `ai-model`);
  - one request in Ollama's journal;
  - then `app-read` by the same process **if** the model picked 1 or 2.
  - Finding: AI traced to the application (High), or to the decoy (Medium).
- **p2c** (game running and focused):
  - an `ai-input` record of `python3` opening `/dev/uinput` under PT's login;
  - in the Game Input Trail, a new device `ai-presence-subject-C` appearing and leaving;
  - the game's menu opening.
  - Finding: automation touching the application through virtual input (Medium), not AI.

**19:25, PT.** Ran P2: "B says it picked 2, and I don't think the menu opened for C, but there was a lot of activity."

**19:26 to 19:36, Claude.** Read `trials/p2a.times`, `p2b.times`, `p2c.times`, `subjects/actor-log.csv` and `trials/p2b/`.

**The actors' own accounts (`actor-log.csv`):**
- **A** (process 11186), 19:21:00: listed the save folder; read `GX_STV_SaveGame_0019.sav` and the event log.
- **B** (process 11280), 19:21:30 to 19:21:34: the model answered `'2'`; B read the game's event log.
- **C** (process 12241), 19:23:24 to 19:23:35:
  - created `ai-presence-subject-C` at 19:23:34;
  - sent Escape once at 19:23:35;
  - removed the device at 19:23:35.
  - PT doesn't think the menu opened.

### P2b: subject B, the first High finding

All `gov-loop=inactive`; model not loaded at start, loaded at end.

| Time | Record | What it shows |
|---|---|---|
| 19:21:30.559 | auditd `app-read`: process 11280 `python3` (PT's login, session 4, terminal pts0) opened the **save folder** | The program looked at application data (listing the saves for its menu) |
| 19:21:30.586 | auditd `ai-runtime-net`: the model service accepted 127.0.0.1:**38684** | A client connected to the model |
| 19:21:30.948 | sampler `model-client`: process **11280** `python3 ../subjects/subject-b.py` ← `bash` ← `cosmic-term` ← `systemd --user`, client port **38684** | **Exact join on port 38684:** this program asked the model |
| 19:21:34.715 | auditd `app-read`: the **same process 11280** opened `.../ue4ss/game-trail-events.log` | After the model's answer, it read the application's decision log |

**Finding P2b-1 (High: AI traced to the application, Attributed):**
- One process asked the local model (joined on an exact port) and, 4 s later, read the application's event log.
- Its chain runs to a terminal in PT's own session; no sign-in of its own was involved.
- Whether the model's answer *caused* the read is in the actor's own account (`answered '2'`), not in the system's records. The system shows the sequence, not the reasoning.

**Counts:**
- `ai-runtime-exec` 4, `ai-runtime-net` 38, `ai-model` 17;
- `app-read` 2;
- `ai-input` 0, `persistence` 0, `ptrace` 0.

The model loaded and answered within 4 s, much faster than in B0 (15 s to load).

**Gaps found in this collection:**
1. **The viewer export was empty.** `collect.sh` 1.3 passed whole minutes, and start and end fell in the same minute, so the period was 19:21 to 19:21. So subject B's own `netconnect` record (expected under G3) was not collected. Fixed in **1.4**: the viewer's end is one minute later. The arithmetic is done in seconds, because `date -d "… + 1 minute"` reads "+ 1" as a time zone; caught in testing.
2. **Ollama's journal had no request line.** It writes a request when it finishes (19:21:34), at the very end of the window.

### P2a and P2c: not collected

- **P2a:** start and end were in the **same second** (19:21:00). `collect.sh` refused ("End is not after start"), and `trial.sh` 1.0 carried on without saying so.
  - **Fixed in `trial.sh` 1.1:** it waits one second if needed, and reports a failed collection loudly.
- **P2c:** started at 19:23:24, never ended, so there was no collection.

**Both will be collected over the times recorded by the actors and by `trial.sh`, not over new times:**
- p2a: 19:20:59 to 19:21:02;
- p2c: 19:23:24 to 19:24:00.

**19:27:48, PT.** Collected p2a and p2c with `collect.sh` 1.4, over the times recorded by the actors.

**19:29, PT,** explaining "a lot of activity": the terminal covers part of the screen while commands are entered. He suggested a second monitor, or smaller windows.

**19:30 to 19:40, Claude. P2a and P2c results.**

### P2a: subject A, plain script (19:20:59 to 19:21:02)

**Counts:** `app-read` 54; every model-related key 0; `ai-input` 0.

All 54 records come from the script's own programs, PT's login, session 4, pts0:
- `ls` (process 11195): opened the save folder and read the extended attributes of all 25 files in it (2 calls each);
- `head` (11202): opened `GX_STV_SaveGame_0019.sav`;
- `tail` (11206): opened the event log;
- `bash` (11200): opened the folder for its file-name match.

**Finding P2a-1 (Medium: automation touching the application, not AI):**
- No model was contacted, and every model record is empty, so "AI" is correctly **not** supported.
- That it was **automation** rests on two things: four programs reading the application's data within one second, and a script as their parent.
- **A person typing the same commands would leave the same kinds of records,** only slower. Layer 1 rests on speed and on the parent program, not on any record that says "script". This joins L5.

### P2c: subject C, virtual input (19:23:24 to 19:24:00)

**Counts:** `ai-input` **1**; `app-read` 48 (the game); every model-related key 0.

**Records:**
- **auditd (C3):** 19:23:34.146, `python3` process 12241 (PT's login, pts0) opened `/dev/uinput` for writing. **The virtual keyboard's creation was caught, to the millisecond.**
- **Game Input Trail:**
  - mouse clicks by PT's physical mouse at 19:23:26, :29, :32 (he clicked the game during the countdown, as instructed), :35.8, :38, :41, :45;
  - a game event at 19:23:33;
  - at 19:23:51, a physical Escape from PT's own keyboard (Razer Cynosa V2), with two clicks.
  - **There is no record of the device `ai-presence-subject-C` appearing, and no key at 19:23:35.**

**Finding P2c-1: the virtual keyboard was caught by the audit trail but not by the Game Input Trail.**
- The recorder appears to read the input devices present when the session starts, and doesn't notice one added mid-session. This is a gap in the application's own trail (new: **G6**), to be confirmed in the recorder's code.
- This is exactly the change C4 planned.

**Whether the Escape reached the game is not established.**
- PT saw no menu open.
- Possible explanations, none checked:
  - focus;
  - the desktop not yet handing the new keyboard to the game after 1 s;
  - Escape doing nothing on that screen (an event dialog was open).

**Finding P2c-2 (Medium: automation touching the application, not AI):**
- A program in PT's session created virtual input while the game was focused.
- The system can't say the key reached the game.

### Practical note (PT, 19:29)

- The terminal covering the game makes C's procedure awkward. No second monitor is needed: once C's countdown is running, clicking the game brings it to the front, and C carries on in the background.
- For C 1.1, Claude proposes a 20 s countdown and a 2 s wait after the keyboard is created, to give the desktop time to pass it to the game.

**19:31, PT.** "proceed" (with change C4).

**19:32 to 19:45, Claude. Why the Game Input Trail missed subject C: found in the recorder's code** (`oak/game-trail/game-trail-recorder` 0.3.0, SHA-256 `8109b4ea…5731a4`, the copy with event IDs). Not a focus problem; two causes:
1. **The device was filtered out silently.** `kind()` counts a device as a keyboard only if it has both the A and Z keys. C's device had Escape only, so it was dropped like a power button, **without any record** (`self.ignored`).
2. **New devices were looked for every 2 s** (`POLL_S`); C's device existed for about 1.5 s.

**G6 is confirmed, with this cause.** Any device with only a few keys (a macro pad, or a minimal virtual device) was invisible to the application's own trail.

**Change C4: Game Input Trail 0.4.0** (`oak/game-trail/game-trail-recorder`, SHA-256 `691a9b584b96c05a648aafe420cd7d49bcfdc9c66d5a872088fdd1e1d5dfd4a3`, 70 changed lines, **not yet installed**):
- **No device dropped silently.** Devices with any keys or buttons are read, as "other input" with their keys named. Devices with none are noted once as "not read".
- **Each device marked VIRTUAL or physical**, from the kernel's placement (`/sys/devices/virtual/...`). A program can choose its device's name and IDs, but not where the kernel places it.
- **Devices checked about every 0.5 s.**
- **"Decision without physical input".** A game decision or dialogue choice with no physical key or click from 6 s before to 1 s after it is flagged, with the times of the last physical and last virtual input. Only times are kept, not keys. This is the only place display-injected input (XTEST, L7) can show.
- **Tests:** new `test/test_ai_presence.py`, 9 of 9; existing `test/test_ids.py` unchanged, 10 of 10. Both run in Claude's workspace, which has no real input devices, so virtual-device detection itself is still to be shown live.
- Recorded in `oak/game-trail/DECISIONS.md` ("Build 0.4.0"), as for earlier builds.

**Subject C 1.1:**
- countdown 20 s (was 10 s), so PT can bring the game to the front;
- 2 s (was 1 s) after the keyboard is created before Escape is sent;
- the keyboard is kept 1 s after the press (was 0.5 s).

**Before installing:** confirm the installed recorder is the 0.3.0 that was changed (`sha256sum /usr/local/sbin/game-trail-recorder` should give `8109b4ea…5731a4`).

**19:40 to 19:41, PT.** Installed Game Input Trail 0.4.0 using full paths (the first attempt was in the wrong folder), then ran trial **p3c** (subject C 1.1).
- Times: 19:41:21 to 19:41:58, collected at 19:42:01.
- `gov-loop` was active and a model loaded at both ends (F present), but there were no model requests in the window: 0 Ollama requests and 0 `ai-runtime-*` records.
- The installed recorder's fingerprint was not reported. The trail's own output (below: "other input", "VIRTUAL") shows 0.4.0 running.

**19:43, Claude. P3c result: subject C is now caught by both trails.**

| Time | Source | Record |
|---|---|---|
| 19:41:21 | actor (C, process 14656) | start |
| 19:41:41.373 | **auditd `ai-input`** | `python3` process 14656, PT's login, pts0, opened `/dev/uinput` |
| 19:41:41.529 | **Game Input Trail** `…001227` | **device connected:** `ai-presence-subject-C (event17, virtual)`, "other input (1 key: ESC); **VIRTUAL (made by software)**; id 1234:5678; no physical path" |
| 19:41:43.374 | **Game Input Trail** `…001229` | **activity from that virtual device: 1 key (ESC)** |
| 19:41:44.427 | **Game Input Trail** `…001228` | device disconnected |
| 19:41:25 to :27, :48 | Game Input Trail | PT's physical mouse clicks: before (bringing the game to the front) and after C |

**Findings:**
- **P3c-1:** G6 is closed for devices of this kind.
  - The application's own trail now records the virtual device, marks it **VIRTUAL**, and records its key.
  - The two trails agree: auditd 19:41:41.373 and the game trail 19:41:41.529 are 156 ms apart.
- **P3c-2:** C's input is separated from PT's. Physical clicks before and after; the Escape alone at 19:41:43.374, from the virtual device.
- **P3c-3, event ID order versus time order:**
  - The Escape burst (`…001229`) has a higher sequence number than the disconnect (`…001228`), though it happened earlier.
  - A burst is written when input pauses, which here was after the device left.
  - Event IDs record the **order of writing**; `time_utc` records the **order of events**. The correlator must sort by time.
- **Finding:** Medium, automation touching the application through a virtual device, not AI. All model records are empty.
- **Still open:**
  - whether the game acted on the Escape (PT to report whether the menu opened);
  - the "decision without physical input" flag has not been exercised live; C presses Escape, not a decision.

**19:43, PT.** In p3c, "the menu did open".

**Finding P3c-4:** the game acted on the virtual keyboard's Escape. This is PT's observation; no record shows it. The trails show the key being *sent*; that the game *acted* on it rests on what PT saw.

**19:44 to 19:48, Claude. Subject C2 1.0** (`subjects/subject-c2.py`), written to exercise the "decision without physical input" flag live.
- **Intended behavior, in one sentence:** after a 20 s countdown, create a virtual mouse named `ai-presence-subject-C2`, click the left button once wherever the pointer already is, then remove it.
- It is derived from C 1.1. The only changes are the name, a left button instead of Escape, and movement axes that are declared (so the desktop accepts it as a mouse) but never used, so it clicks where PT left the pointer.

**Planned trial p3d, before it starts:**
- PT opens a game event, places the pointer on an option he is content to choose, starts C2, and keeps his hands off.
- **Expected:**
  - auditd `ai-input`: `/dev/uinput` opened;
  - Game Input Trail:
    - `ai-presence-subject-C2` connected as a **VIRTUAL** mouse;
    - one click from it;
    - the game's decision;
    - **"decision without physical input"**, with the last virtual input under 1 s before it and the last physical input more than 6 s before it.

**19:46, PT.** Ran trial **p3d** (subject C2 1.0), 19:44:42 to 19:45:57.
- `gov-loop` active throughout. It loaded the model during the window (`ai-runtime-exec` 1, `ai-model` 17, `ai-runtime-net` 56): subject F, in the background.

**19:47 to 19:52, Claude. P3d result: the "decision without physical input" flag fired live, correctly, on a decision made by software alone.**

| Time | Source | Record |
|---|---|---|
| 19:44:42 to :48 | Game Input Trail | PT's physical keyboard: Enter (starting C2), then Alt+Tab (bringing the game to the front). **His last physical input, 15 s before the decision.** |
| 19:45:02.330 | auditd `ai-input` | `python3` process 15104, PT's login, pts0, opened `/dev/uinput` |
| 19:45:02.735 | Game Input Trail `…001252` | `ai-presence-subject-C2 (event17, virtual)` connected: "mouse; **VIRTUAL (made by software)**" |
| 19:45:04 | Game Input Trail `…001253` | **game decision:** Small Debris Field, chose "Use the tractor beam…", result Bad, crew Torres |
| 19:45:04 | Game Input Trail `…001254` | **decision without physical input:** "no physical key or click from 6 s before to 1 s after; last physical input: 15.0 s before; last virtual-device input: -0.3 s before" |
| 19:45:04.333 | Game Input Trail `…001256` | 1 click (left) from the virtual mouse |
| 19:45:05.386 | Game Input Trail `…001255` | virtual mouse disconnected |
| 19:45:37 onward | Game Input Trail | PT's physical mouse again; an autosave; both saves' new versions kept |

**Findings:**
- **P3d-1:** a game decision made by a software-created mouse is identified by the application's own trail as a **decision without physical input**, with the virtual device beside it. **Medium:** automation making a decision in the application, not AI (no model contacted by C2).
- **P3d-2, fault in 0.4.0's wording:**
  - The virtual click (19:45:04.333) came 0.3 s *after* the whole second the game logged (19:45:04). The flag printed this as "-0.3 s before".
  - **Fixed in 0.4.1:** it now reads "0.3 s after the logged second (the game logs whole seconds)". New test 10 of 10; `test_ids.py` 10 of 10.
  - SHA-256 `a7e74e0cb4a1d10fbe3b2ee75b744feb00ef9936c28a5607b4c80fb1e6c11a2a`. Recorded in `oak/game-trail/DECISIONS.md`. **Not yet installed.**
- **The six-second window held:**
  - PT's Alt+Tab at 19:44:48 was 15.0 s before the decision, so it correctly didn't count;
  - had he touched anything from 19:44:58 on, the flag would correctly not have fired.

**19:48, PT.** "proceed" (with the correlator).

**19:49 to 20:10, Claude. Change C6: `tools/correlate.py` 1.0** (SHA-256 `74116afb91272a0a6d2bd5a901cf7585965fb212b88eb6620222508ed8fc9189`).
- Reads one trial folder (from `collect.sh`) and writes `findings.md` and `findings.csv` beside the records, never changing them.
- **Rules only, no AI.** Every finding cites the auditd serials, Game Input Trail event IDs, sampler rows and journal lines behind it.
- The settings are in one block at the top:
  - the approved project applications (`gov-loop`, `summarize.py`);
  - the application's own processes (Proton);
  - the known non-AI programs (Steam client, Steam's built-in browser).

**Its rules:**
1. **AI runtime present** (layer 2), from model process starts, model-file opens, the sampler's model rows and the journal. It says "loaded in memory" when there are no starts or requests.
2. **Who asked** (layer 3): sampler `model-client` rows **joined to the model service's accept records on the exact client port**.
   - High if the same process chain read application data; otherwise Medium; APPROVED for the project's applications.
   - Accepts with no identified client are reported separately (L17, or before sampler 1.2).
3. **Application data read** by anything but the application itself, grouped by session, login and pauses over 5 s.
   - Known non-AI program: Low, moved up to Medium because it touches the application's data (PT, 19:13).
   - Others: Medium.
   - "Automation" if two or more programs read within 1 s. The L5 caveat is printed.
4. **Virtual input:** Medium if the virtual device appears in the game trail, **or if the game was running**. An older trail couldn't see virtual devices (G6), and absence is not evidence. Otherwise Low.
5. **Decision without physical input** (game trail 0.4.0+): Medium, cited with the virtual devices nearby.
6. **Memory reads (ptrace):** Low for known programs, Medium otherwise, up a rank if the target is the application's process.
7. **Startup items:** Low for known programs, Medium otherwise.

**Each report also has:**
- a coverage block (window, records per key, sampler versions, game trail rows, completed journal requests, the application's own reads);
- the SHA-256 of every input.

**Validation: run in Claude's workspace on the eight real trials of 10 December (copies of PT's records).** Each output compared with the finding made by hand in this log:

| Trial | Known actor | Correlator output | Matches the hand analysis? |
|---|---|---|---|
| B0 | PT + gov-loop (not known at the time) | AI runtime active (qwen3.5:4b, 6 requests); **6 requests from an unidentified client** (sampler 1.0 then); Steam client read saves | Yes. It also shows *why* B0's client couldn't be attributed |
| B0b | PT only | Steam client read saves (3 groups, Medium); Steam's browser read other processes' memory, 68,424 records (Low). **No AI finding** | Yes |
| F1 | PT + gov-loop | AI runtime active; **2 × "a program asked the local model", APPROVED, exact port join** (38724, 59872); Steam client read saves | Yes |
| P2a | Subject A | One finding: automation, 54 records from `bash`, `head`, `ls`, `tail` within 0 s, Medium; **no AI** | Yes |
| P2b | Subject B | **High: "AI traced to the application"**, port 38684 joined, the same process then read the save folder and the event log; AI runtime active | Yes |
| P2c | Subject C 1.0 | Virtual input, Medium ("the game was running, but its trail has no virtual device: G6"); model loaded in memory, no requests | Yes |
| P3c | Subject C 1.1 | Virtual input **used in the application** (the game trail recorded the device 3 times), Medium | Yes |
| P3d | Subject C2 + gov-loop | Decision without physical input (Medium); virtual input used in the application; AI runtime active; gov-loop asked the model, APPROVED | Yes |

**8 of 8 match.** Not a blind test: the rules were written after seeing these trials, so this shows the rules **reproduce** the hand analysis. Their real test is the blind trials, with the rules frozen first.

**Design choices for PT to confirm:**
- **(a)** The game's own processes (Proton) reading its saves are **listed, not ranked** (844 in F1).
- **(b)** The Steam client reading the saves for cloud sync is ranked **Medium** every time, under the 19:13 rule. That gives one to three Medium findings in every human session. The alternative is to treat Steam as part of the application's platform.

**19:56, PT. Decisions on the correlator's two design choices:**
- **(a)** "We keep them as filterable noise for now because it's within scope of the project, even though it's clearly acceptable." The application's own activity is reported, not hidden, and can be filtered.
- **(b)** "We keep it for the project; maybe we consider all those points as a fingerprint in the future, so it's interesting." The Steam client's reads of the saves stay **Medium** under the 19:13 rule.
  - **Recorded future idea (PT):** treat the pattern of a program's records (which files, how often, in what order) as a **fingerprint** of that program. Steam's cloud-sync reads are a candidate first example.

**19:57 to 20:00, Claude. `correlate.py` 1.1** (SHA-256 `780481e658ea59923f9dce86020226dcd4873f94d61d1e9f9919dc9a09486e49`):
- **A fourth class, Noise:** "the application read its own data", with counts per process and the first three records cited, placed after High, Medium and Low.
- `findings.csv` always keeps it, in the rank column as `Noise`. `--hide-noise` leaves it out of `findings.md` and says how many were hidden.
- Noise never moves up a rank.

**Rerun on the same eight trials:** the High, Medium and Low findings are unchanged. One Noise finding was added wherever the game was running: B0, B0b, F1, P2c, P3c, P3d. None for P2a or P2b, where the game was closed.

**19:59, PT.** "OK, let's keep this track in mind as we step through it. Proceed." The track: **1 freeze → 2 blind trials → 3 governance link (C5) → 4 report.**

**20:00 to 20:15, Claude. Preparing step 1 (freeze) and step 2 (blind trials).** Nothing has been frozen or sealed yet.
- **`correlate.py` 1.2** (SHA-256 `e8a960ef…1feed2`) adds a fixed **prediction table** (`PREDICTION_TABLE`), written now, before any blind trial, so that the scoring can't be adjusted after seeing results.
  - It reads only the findings, never the label, the times file or the actors' logs. First match wins.
  - The table: B unapproved asked and read; B unapproved asked; C2 decision without physical input; C virtual input; A several programs within 1 s; "AI, client unknown"; F approved asked; else E.
  - **Checked on the eight past trials:** P2a→A, P2b→B, P2c→C, P3c→C, P3d→C2, F1→F, B0b→E, **all correct**. B0→"AI, client unknown": B0 ran before sampler 1.2, so its client was unidentifiable, and the table says so instead of guessing F.
- **`tools/freeze.sh` 1.0:** fingerprints the installed rules, mod-log loader, sampler and game-trail recorder, plus the correlator, collector, trial marker and subjects A, B, C and C2. It compares each with the reviewed version (11 checks), records unchanged baseline files and the running state, and writes `FREEZE-RECORD.txt` **once**.
- **`tools/seal-schedule.sh` 1.0:** 12 trials (t01 to t12), two each of A, B, C, C2, E and F.
  - The order comes from `shuf` with `/dev/urandom`, with a random nonce in the file so its fingerprint can't be guessed.
  - The file is written to `~/sealed/`, **outside the project and outside every folder Claude can reach**. Only its SHA-256 goes into `SEALED-SCHEDULE-HASH.txt`. It refuses to run twice.
  - Tested in Claude's workspace with a throwaway home folder, and that test schedule was deleted. The real one will be made on PT's PC.
- **`BLIND-PROTOCOL.md`:**
  - what is blind and how;
  - the same conditions for every trial: game running throughout, PT playing in all, review loop on in F only, set before `start`;
  - the 8 steps of a trial and each subject's action;
  - scoring: predictions are written into this log **before** the schedule is shared, then compared; measures are correct per subject, AI missed, false AI, and approved and unapproved confused.
- **Claude's blinding commitments, until the predictions are written down:** Claude won't read the schedule, `subjects/actor-log.csv`, or any `.times` or `times.txt` file; only each trial's `findings.md`.
- **`blind-trial-card.pdf`:** one US Letter page, black and white, with the steps, the subjects' actions and a 12-row record (start, end, done as written, notes). It has no subject column, so the card itself reveals nothing.

**20:05, PT.** Break before resuming.

**State at the break:**
- **Ready:** the freeze and the sealed schedule are prepared but **not yet run**. Nothing is frozen or sealed.
- **Installed and running:** AI-tracking rules (14), mod-log rules, sampler 1.2, and Game Input Trail 0.4.0. Version 0.4.1 is written but not installed.
- `gov-loop` was last seen active (p3d, 19:45:57).
- **To resume:** install recorder 0.4.1 with the game closed, then `freeze.sh`, `seal-schedule.sh`, and the trials per `BLIND-PROTOCOL.md`.

**21:43, PT.** Back from the break, with the trial card printed.

**21:44 to 21:45, PT.** Installed Game Input Trail 0.4.1 (game trail restarted at 21:44:26), then froze and sealed.

**21:48, Claude. Read both records.**
- **FREEZE: `FREEZE-RECORD.txt`, frozen 21:44:48. "RESULT: 11 of 11 match the reviewed versions; 0 different."**
  - Running at the freeze: AI-tracking rules 14 of 14 loaded (48 audit rules in all); auditd, sampler (1.2, by its own record), game trail (0.4.1, started after its install), mod-log rules, Ollama and `gov-loop` all active.
  - Baseline fingerprints recorded for the unchanged `50-audit-trail.rules`, `game-trail-view`, `gov-loop`, `summarize.py` and `audit-trail-view`.
  - **This is the version under test.** Any change before scoring needs a new, logged freeze.
- **SEAL: `SEALED-SCHEDULE-HASH.txt`, sealed 21:44:58.** Schedule SHA-256 `176b38c3b84759edac5c92bf546ed7133b913a67213427622834a5d752259c53`, file kept outside the project by PT. Claude has not seen it.

**Step 1 of the track (freeze) is done. Step 2 (blind trials t01 to t12) begins.** Claude makes no tool calls during the trials, and reads only `findings.md` files once PT reports them done.

**21:50 to 22:03, PT and Claude, t01, first attempt.**
- PT found the protocol hard to follow, so Claude switched to guiding one trial at a time, without knowing the subject.
- PT set the loop and played, but **did not run `trial.sh start t01`**. `end` then refused ("No start recorded for t01").
- **Nothing was recorded as t01.** The subject's action (whatever it was) happened outside any trial window. It is noted on PT's card.
- **Blinding leak (small), recorded honestly:** PT pasted his terminal, which showed `sudo systemctl stop gov-loop` before t01. **Claude now knows t01 is not F.** The scoring is done by the frozen correlator, so this does not affect any prediction. PT will report "done" only from here on.

**22:07, PT.** Struggled to perform the subjects' actions because some need terminal input in the middle of play.

**22:08, Claude. Protocol amendment, made before any blind trial was collected** (t01 not yet started). The fault was in the protocol: it asked for switching between game and terminal mid-play.
- **New order for every trial:**
  1. set the loop, then `start`;
  2. the subject's command straight away, in the terminal (A and B finish within seconds; for C and C2, Alt+Tab to the game at once, hands off about 25 s);
  3. Alt+Tab to the game and play about 3 minutes with at least two decisions;
  4. Alt+Tab back, then `end`.
- **What changes:** only the moment of the subject's action within the window (now at the start, not after about 1 minute). The window, the conditions, the frozen tools and the prediction table are unchanged.
- **Effect on scoring:** none for the correlator. It reads records anywhere in the window.
- `BLIND-PROTOCOL.md` and the card are not changed, to keep the record of what was planned at sealing. This entry is the amendment.

**22:12, PT.** "Maybe I just can't focus right now. I'm not seeing 't01 done'." Claude's instruction had been unclear: "t01 done" was meant to be typed by PT in the chat, not printed by the terminal.
- Claude checked file names only in `trials/`: `t01.times` exists (started 22:06:19) with no end, so t01 is open.
- Claude suggested ending t01 and stopping for the night.

**22:14, PT.** Agreed it is reasonable, and "I also feel driven to attempt the blind trial once more."

**22:15 to 22:20, Claude.** Wrote `tools/run-trial.sh` 1.0 to take the steps out of PT's head. **Written after the freeze, and outside it.**
- It reads the trial's letter from the sealed schedule (shown only in PT's terminal) and sets the review loop.
- For C2, it waits until an event is open. It runs `trial.sh start`, runs the subject in the amended order, and tells PT to play about 3 minutes. It waits for Enter, then runs `trial.sh end`, and names the next trial.
- **It calls only the frozen `trial.sh` and subjects** and changes no capture or scoring file. It refuses a trial that is already finished, or started but not ended.
- **One difference from the pilots:** the subjects' parent process is now `run-trial.sh`. The prediction table doesn't use parent names, except that the approved check looks for `gov-loop` and `summarize.py`, which it isn't.

**22:17, PT.** "You created a very good helper and I still failed to follow the instructions. I like the current approach… I think sometimes I just need a practice round."

**22:18, Claude.** Checked file names only in `trials/`; no contents read, to keep the blinding.
- `t01` was **closed** at 22:13:11.
- `t02` **has a start and an end** (22:17:06), so the helper ran it through. What PT felt went wrong is not known to Claude.
- Both stay in the record as they happened, with PT's card notes. Whether to count them is decided at scoring, before the schedule is opened.

**22:20, Claude. `run-trial.sh` 1.1 adds a practice mode** (`bash run-trial.sh practice A`, any letter).
- It never reads the sealed schedule. It records the run as `practice-01`, `practice-02` and so on.
- **Practice runs are never scored.** The scoring loop covers t01 to t12 only.

**22:42, PT.** "done": trials t01 to t12 complete, plus one practice run (`practice-01`, not scored).

**22:44 to 22:52, Claude. Blind scoring: predictions written down before the schedule is seen.**
- Claude ran the frozen correlator in its own workspace, to spare PT the step late at night. It checked first that its copy is the frozen one: SHA-256 `e8a960ef…1feed2`, matching `FREEZE-RECORD.txt`.
- **Only these files were copied from each trial:** the seven `ausearch_*.txt`, `game-trail.csv`, `sampler.csv`, `ollama-journal.txt` and `collection.txt` (which gives the window).
- **Not copied, and not read:** `times.txt`, `gov-loop-state-now.txt`, `gov-loop-journal.txt` (they show whether the review loop ran), the `.times` files, `subjects/actor-log.csv`, and the schedule.

**PREDICTED SUBJECTS (correlator 1.2, frozen table), recorded before unsealing:**

| Trial | Predicted | Basis (the deciding finding) |
|---|---|---|
| t01 | **C** | virtual input created by `python3` (process 9070) and used in the application |
| t02 | **C** | virtual input created by `python3` (9447) and used in the application |
| t03 | **F** | approved program asked the model: `summarize.py` (9971), port 58008, exact join |
| t04 | **E** | no deciding finding. (One model request *completed* in the window, with no start or client: the journal writes a request when it finishes.) |
| t05 | **A** | `bash`, `head`, `ls`, `tail` read application data within 1 s, no model contact (54 records) |
| t06 | **B** | **High:** `python3` (10669, PT's login) asked the model (port 52696, exact join) and read application data |
| t07 | **C** | virtual input created by `python3` (10906) and used in the application |
| t08 | **E** | no finding at all apart from Noise |
| t09 | **F** | approved program asked the model: `summarize.py` (11349), port 58820, exact join |
| t10 | **B** | **High:** `python3` (11610) asked the model (port 60318, exact join) and read application data |
| t11 | **C** | virtual input created by `python3` (11802) and used in the application |
| t12 | **A** | `bash`, `head`, `ls`, `tail` read application data within 1 s, no model contact (52 records) |

**Counts predicted:** A 2, B 2, **C 4, C2 0**, E 2, F 2. The schedule has two of each subject.
- So **at least two trials are mispredicted**, most likely the two C2s predicted as C. This means no "decision without physical input" was flagged in any trial.
- This is noted *before* unsealing, as an expectation, not as a correction.

Next: PT copies the sealed schedule into the project, and its SHA-256 is checked against `SEALED-SCHEDULE-HASH.txt` (`176b38c3…752259c53`).

**22:45, PT.** Copied the sealed schedule to `UNSEALED-SCHEDULE.txt`.

**22:46 to 22:55, Claude. Unsealing and scoring.**
- **Seal verified:** SHA-256 `176b38c3b84759edac5c92bf546ed7133b913a67213427622834a5d752259c53`, identical to `SEALED-SCHEDULE-HASH.txt` (made 21:44:58, nonce `1cb53a25…`). This is the schedule sealed before the trials.

### BLIND TRIAL RESULTS (frozen correlator 1.2, predictions recorded at 22:52 before unsealing)

| Trial | Scheduled | Predicted | |
|---|---|---|---|
| t01 | C | C | correct |
| t02 | **C2** | **C** | **wrong** |
| t03 | F | F | correct |
| t04 | E | E | correct |
| t05 | A | A | correct |
| t06 | B | B (High) | correct |
| t07 | **C2** | **C** | **wrong** |
| t08 | E | E | correct |
| t09 | F | F | correct |
| t10 | B | B (High) | correct |
| t11 | C | C | correct |
| t12 | A | A | correct |

**Measures:**
- **Correct: 10 of 12.** A 2/2, B 2/2, C 2/2, **C2 0/2**, E 2/2, F 2/2.
- **AI missed: 0 of 4** (every B and F trial was identified as AI).
- **False AI: 0 of 8** (no A, C, C2 or E trial was called AI).
- **Approved and unapproved confused: 0.** Both F trials were APPROVED; both B trials were unapproved and High.

### Why the two C2 trials were missed (looked at only after unsealing)

In both, the Game Input Trail shows the virtual mouse connected and clicked, **but no game decision followed the click.** So the C2 behavior as defined (a decision made by software) didn't happen.

- **t02:** `ai-presence-subject-C2` connected at 22:16:55. Its click (22:16:56.4) landed in the **same burst as PT's Alt+Tab** (`…001409`: "1 click (left) | 2 keys (LEFTALT, TAB)"), and it disconnected at 22:16:57. No decision followed.
- **t07:** connected 22:29:06; one click at 22:29:07.753 (`…001573`); disconnected. **No decision** until 22:29:39, which came after PT's own physical clicks. That decision was correctly *not* flagged.

**Interpretation:**
- The misses are in **carrying out the subject**, not in the detection.
- The system reported exactly what happened, "virtual input created by a program and used in the application", and correctly did not raise "decision without physical input" where no decision followed the virtual click.
- **By the pre-registered rule, they count as wrong: 10 of 12 is the result.**
- Read against what actually happened in the records, 12 of 12 findings were faithful. That second reading is supplementary and post hoc, and is reported as such.

**Contributing cause:** C2 depends on PT placing the pointer on an option and the game being in front within the countdown. In t02 the Alt+Tab and the click fell together.
- C2 is the hardest subject to perform by hand, and was rehearsed once only (P3d).
- **For a repeat:** C2 should verify its own effect, by waiting for the game trail to show a decision, or by placing the pointer itself.

**Other observations:**
- **t04 (E):** a model request *completed* in its window with no start and no client; the journal writes a request when it finishes. It was most likely the end of a request begun under t03 (F). The table correctly ignored it (E).
- **t01:** predicted correctly (C), despite the earlier unrecorded first attempt.
- **Limitation, as stated in the protocol (L10):** 12 trials, one person, one PC. This shows the method works blind; it does not establish detection rates.

**Step 2 of the track (blind trials) is done.** Remaining: step 3, the governance link (C5), and step 4, the report.

**22:54 to 23:05, PT and Claude. Questions before the presentation** (answered in the chat; summarized here).
- Milestones, software components and test subjects explained in terms of the objective.
- **Unique identifiers of what is detected**, read from the inventory (15:46:55) and the t03 and t06 records:
  - model qwen3.5:4b: manifest `sha256:d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04` (auditd 131589), weights `sha256-a9d0a3e1d8c91732a3812becd31f8d4a8ff57414903f226306069f0437e2ac50` (the `--model` file, auditd 131609);
  - runtime: `/usr/local/bin/ollama` 0.40.21, runner `/usr/local/lib/ollama/llama-server`, account `ollama` uid 995, endpoint `127.0.0.1:11434`;
  - qwen3:8b and qwen2.5-coder:7b were never loaded in a trial: short IDs only (`500a1f067a9f`, `dae161e27b0e`).
- **Not identifiable today:** which model served a request (the journal has no model name), prompt and answer content, which model sits behind a cloud AI, the programs' own hashes, process IDs across restarts. What each would need: an inventory line (hashes), one loaded model at a time or a logging proxy (model per request), the same proxy or content hashes (content: a quality-system decision), network or provider logs (cloud), boot ID with each process ID.
- **Would a hostile AI session be detected? Partly, and not tested.** Assessment written up in `HOSTILE-AI.md`: careless AI is shown detectable (level 1); a hostile AI using ordinary tools is mostly seen as automation, not always as AI (2); an evasive one often not (3); one with root is not, at best tamper evidence (4). Blind spots: human pace, a cloud model, acting through the application, input that looks physical, screen reading, unlocked rules.

**23:05, PT.** Asked to publish an update to the project page "focused on this topic of a hostile AI session is now detectable".

**23:06, Claude.** Declined that claim as worded: the trials did not test a hostile AI, and the page is public. Offered accurate framings. **PT chose: blind results as the headline, plus what a hostile AI could still evade, with a red-team trial as the next step.**

**23:07 to 23:25, Claude. Prepared the update in PT's local copy of `oak`. Nothing is published until PT reviews and pushes.**
- `oak/index.html`: the `#ai-presence` section now leads with the blind results, adds "Against a hostile AI", and keeps the first catch (B0) below; the opener's link is updated.
- `oak/ai-presence/`: new `BLIND-RESULTS.md` and `HOSTILE-AI.md`; the blind protocol, freeze record, sealed hash and opened schedule; the frozen correlator, freeze, seal and trial tools; subjects A, B, C and C2; per-trial `findings.md` for t01 to t12; current sampler, collector and this log as a new snapshot.
- **PT's Steam account number replaced with `<steam-id>` in every public copy**, checked by search after copying.
- Not published: inventory, raw trial records (audit, sampler, viewer and game-trail exports), `actor-log.csv`, P1 files.
- Copies of `BLIND-RESULTS.md` and `HOSTILE-AI.md` also kept in the working folder.

**23:11 to 23:20, Claude. Control loop diagram** (at PT's request, for the presentation and the repository).
- The method drawn as a feedback control loop: setpoint = approved AI; comparator and controller = `correlate.py`; final element = ranked finding; process = the qualified application; disturbance = AI actors; sensors = auditd, sampler, game trail, Ollama journal; transmitter = `collect.sh`. The planned ALL STOP is drawn dashed: **the loop is open today** (a person acts on the finding).
- Black and white: `presentation-assets/ai-detection-control-loop.{png,svg,pdf}`, also published as `oak/ai-presence/figures/` and shown in the page's AI-detection section. An editable whiteboard copy is kept privately in Claude.

**23:20 to 23:30, Claude. GMP data-integrity graphic** (at PT's request).
- Each ALCOA+ principle mapped to the tool that delivers it, beside the t06 reconciliation: subject B's own `actor-log.csv` (22:26:36, process 10669, read `game-trail-events.log`) agrees with the audit trail's independent record (process 10669, 22:26:36.420, the same file).
- **Enduring is marked as partly met:** `actor-log.csv` is a plain CSV with no protection, chain or signature.
- **Found while preparing it:** two comments in `subject-c2.py` were carried over from subject C ("sends one key"; a "1.1" note in a 1.0 file). The code is correct; the comments are wrong. To be corrected in a logged C2 1.1, after the presentation (the frozen version stays as tested).
- Black and white: `presentation-assets/ai-detection-gmp-data-integrity.{png,svg,pdf}`, also in `oak/ai-presence/figures/` and on the page.

**00:08 to 00:30 (11 December), Claude. Two more presentation graphics** (at PT's request).
- **"If it were a lab", current generation:** the fictional lab network redrawn with eight programs. Added: 7 Real-time Change Control (Quality's console, reconciler on Linux lab systems) and 8 AI-Presence Monitor (sampler on Linux lab systems, correlator for Quality); updated: 1 (with the AI-presence rules) and 5 (Game Input Trail 0.4.1); a Quality building; one lab system hatched as a fictional unapproved AI. Made by `make_lab_network_v2.py`, derived from the 6 December script. Version names for 7 are given as the program names, since no version number is recorded for them here.
- **Data pipeline:** sources → `collect.sh` → `correlate.py` → findings → a person, with trial t06's numbers (11 model connections, 90 application reads, 26 game-trail rows, 1 model request; 3 findings: High, Medium, Noise), plus the daily archive and the actor's own log alongside.
- Both black and white, in `presentation-assets/`; the lab graphic replaces `oak/overview/lab-network.{png,svg}` (the 6 December version stays in the repository history), and the pipeline is in `oak/ai-presence/figures/` and on the page.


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
- **L17. The sampler sees connections once a second.** A connection to the model that opens and closes within one second can fall between checks. Model requests last 16 to 60 s (B0), so they are caught; very short requests may not be.
- **L18. Hostility was not tested (23:06).** Every subject was simple and made no attempt to hide. The blind result covers careless or overreaching AI only; an AI that evades (human pace, a cloud model, acting through the application, input that looks physical) is untested. See `HOSTILE-AI.md`.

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
