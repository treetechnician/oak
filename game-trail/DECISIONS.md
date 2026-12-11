# Game Input Trail — design decisions

A running record of the choices made while designing the game audit trail, kept for the follow-up presentation materials.

## D1. Which game, and is it safe to record? (5 December 2026)

**Game:** Star Trek: Voyager - Across the Unknown (Steam app 2643390). Story-driven, single-player survival strategy game built on Unreal Engine 5.6, running on Pop!_OS through Proton. No anti-cheat.

**Decision:** record from outside the game by reading the input devices passively. Nothing is injected into the game process or reads its memory.

## D2. What level of input detail? (5 December 2026)

| Option | Outcome |
| --- | --- |
| Every key press and click as its own entry | Built in 0.1.0, then judged **excessive**: one entry per click doesn't show intent |
| Mouse movement | **Dropped**: not needed |
| Reconstructing typed words and sentences | **Dropped**: the game is played almost entirely with the mouse, so nearly all captured text would come from outside the game (messages, searches, passwords). Under COSMIC/Wayland the recorder can't tell which window has focus |
| Activity bursts (inputs grouped between pauses) and typing as counts only | **Agreed** for 0.2.0 |
| Input devices connected, and when they connect or disconnect | **Kept**, by request: shows every device able to send input |

## D3. How to capture in-game decisions, the project goal (5 December 2026)

**Requirement (from the user):** capture the decisions made in the game *automatically* and *objectively*. Capturing decisions is a better demonstration of the project's goal than activity bursts.

**Findings:**
- The game's log folder (`Saved/Logs`) is empty: the released build doesn't write logs by default.
- Save files (`Saved/SaveGames/<SteamID>/*.sav`) are base64 text. Decoded, each has a 16-byte header (decoded length, a 32-bit checksum-like value, then 1, 1) followed by compressed data at about 7.5 bits of entropy per byte, starting with the same 10-byte signature (`e7ee66c60c706172777f`) in every file.
- zlib, deflate, gzip, LZMA and bzip2 don't open it. Unreal Engine 5 games often use the proprietary Oodle compressor; that is possible here but not confirmed.

**Options considered:**

| Option | Automatic? | Objective? | Outcome |
| --- | --- | --- | --- |
| Steam achievement unlocks as decision markers | Yes | Yes | **Rejected**: very low value for the project |
| Captain's log hotkey (player types a note of intent) | No | No | **Rejected**: subjective. A good idea, but the record must be automatic |
| Steam screenshots (F12) archived into the session | Partly | Yes | Pragmatic, but needs a key press |
| **A. `-log` launch option**: ask the game to write its own log | Yes | Yes | **Chosen first**: a two-minute test, and the cleanest source if it works |
| **B. Automatic window capture + OCR** at each save (then at menu clicks) | Yes | Yes | Next, if A doesn't give decision events |
| **C. Decode the save files** with the game's own decompressor | Yes | Yes | Last resort: richest data, but days of reverse-engineering work, possible licence conflict, and fragile across game updates |

**Decision:** try A now; move to B, then C, only if the previous step falls short.

### A — test record

- Launch option set: `-log` (Steam › game Properties › Launch Options)
- Test date: 5 December 2026, about 14:58 to 15:34 ET: played a new campaign (save slot 04) with at least one decision and saves
- Result: **no log written.** `Saved/Logs` in the Proton prefix stayed empty, and the install folder's `STVoyager/Saved` has no `Logs` folder. The released build ignores `-log`. The new saves were written normally (latest 15:33)
- Conclusion: **A closed; move to B** (automatic window capture + OCR). The `-log` launch option can be removed

### B — correction before testing

- B assumed the game autosaves after events, so a save would mark "something just happened." **The user corrected this: events don't trigger autosaves.** Capturing at saves would therefore miss decisions.
- The only automatic trigger left for B is the click itself: capture the screen at the moment of each mouse press, before the game reacts, and keep a capture only when the on-screen text has changed.

### Further options raised (5 December 2026)

| Option | Automatic? | Objective? | Notes |
| --- | --- | --- | --- |
| **D. Steam's built-in game recording** | Yes | Yes | Background video of every session; the trail becomes the index into it. The game may also send its own events to Steam's timeline (unknown). No code; costs disk space |
| **E. Game event logger mod (UE4SS)** | Yes | Yes | A community mod loader for Unreal Engine games, with support for UE 5.6 and known use under Proton. A small script watches the game's own functions and writes a log line when, for example, a choice is confirmed. Only route that produces decision text automatically |

**Decision (user's preference): E.**

**What E changes, recorded deliberately:**
- It departs from D1's principle that nothing touches the game. Decision capture now runs *inside* the game process. The input recorder stays passive and separate.
- Finding the right game functions is reverse-engineering work, done with UE4SS's own tools (object and function dumps).
- Possible conflict with the game's licence terms; for personal, single-player use only, and the mod stays private.
- Any game update can break it.

**Safeguards before starting:**
- Full backup of all save files taken 5 December 2026 (30 files, 5.9 MB) to `game-trail/save-backup-2026-12-05/`, because a mod fault could damage a save and Steam Cloud would copy the damage.
- UE4SS can be switched off without uninstalling (`--disable-ue4ss` launch option), or removed by deleting its files.

### E — plan

1. Install UE4SS (experimental build, for UE 5.6) into the game's `STVoyager/Binaries/Win64` folder, with Steam launch option `WINEDLLOVERRIDES="dwmapi=n,b" %command%`.
2. Confirm it loads: `UE4SS.log` appears next to the game executable.
3. Dump the game's classes and functions; search them for choices, events, away missions, crew and research.
4. Write a small logging script that hooks those functions and writes one line per decision to a log file.
5. Have the recorder add those lines to the session record, as "game event" entries.

### E — step 2 test record

- Test date: 5 December 2026, about 16:03 ET (UE4SS log times are UTC: 21:03:20 to 21:03:37)
- Result: **UE4SS loaded under Proton on the first try.** No file move was needed. The log shows UE4SS v4.0.0 Experimental, engine version 5.6 detected, all core engine addresses found, and a clean start and stop of its event loop. Three "Could not find" lines are normal fallbacks, not faults
- Conclusion: **step 2 passed; move to step 3** (dump the game's classes and functions)

### Trail-integrity decision: cheat and console mods switched off

- UE4SS ships with mods that turn on the game's cheat manager and developer console, and the log confirmed both were active ("Enabled CheatManager").
- A record meant to be objective should come from a game where cheats can't be used, so these were switched off in `ue4ss/Mods/mods.txt`: CheatManagerEnablerMod, ConsoleEnablerMod, ConsoleCommandsMod. The Blueprint mod loaders (BPModLoaderMod, BPML_GenericFunctions) were also switched off because nothing here needs them. Fewer mods means less running inside the game.
- Kept on: Keybinds, which provides the dump shortcuts (Ctrl+J object dump) needed for step 3.

### E — step 3 record: object dump

- Dump taken 5 December 2026, about 16:08 ET, with a decision on screen (Ctrl+J; 72 MB, about 314,000 lines). It was not affected by the autosave that followed the choice.
- Findings: the game has its own code module (`STVoyager`, about 2,600 functions) and uses a third-party dialogue plugin (`MounteaDialogueSystem`). The function names make the decision points readable, for example:
  - bridge dialogue: `STVDialogueChoice:SetContent` (carries the choice text shown), `STVDialogueWindow:OnOptionSelected_Implementation` (the selection)
  - dilemmas: `STVMultipleChoiceWidget:SetDilemmaText`, `STVMultipleChoiceEventInstance:OnChoiceMade` (choice number)
  - events and travel: `STVEventSubsystem:StartEventById`, `CompleteCurrentEvent`, `STVJourneySubsystem:DeclareTravel`, `OnPlayerDeclaredWait`
  - quests, building, research, crew: `STVQuestSubsystem:OnQuestLineStart/Progress/End`, `STVConstructionManager:ConfirmBuild`, `STVAbilitySubsystem:OnResearchCompleted`, `STVHeroManager:AddHeroToPlayer`
- A name in the dump doesn't prove the function fires during play (the game's native code can bypass the hook point), so step 3 adds a test.

### E — step 3b: discovery probe

- `GameTrailProbe` mod (copy kept in `game-trail/ue4ss-mod/`): hooks 44 candidate functions and only listens. It writes one line per call, with the UTC time, function and parameters as text, to `ue4ss/game-trail-probe.log`. It does not call, change or block anything in the game.
- The test session's log shows which candidates actually fire and what text they carry. Only those go into the final logger (step 4); the probe is then switched off.

### E — step 3b, probe run 1 (5 December 2026, 16:17 to 16:27 ET)

- All 44 hooks registered; the game ran normally.
- **Fired:** only the game's outcome notices: arrived at a point of interest (5), research completed (4), building completed (1), combat finished (1), crew condition changed (94, including a burst of about 60 at one moment).
- **Did not fire:** any of the decision functions (dialogue choice, dilemma choice, event start/complete, travel, building confirmation).
- **Why:** the game's own C++ code calls those functions directly, bypassing the point where UE4SS listens. Functions called *through* the engine's event system (the outcome notices) are visible; direct calls are not.
- The log file was written next to the game's .exe rather than in the `ue4ss` folder (the game's working folder). Kept as `probe-run1-2026-12-05.log`.

### E — probe 0.2

- The decision screens are mostly built in the game's script layer (Blueprints), which *does* run through the listening point. These scripts load only when a screen first opens, so 0.2 watches for each decision screen being created and then listens to that screen's own functions.
- For point-of-interest choices it reads the event title, the option chosen, the result text, the result type and the crew member involved straight from the game's data, which is the objective record wanted.
- Outcome notices now include detail (crew member and condition; research item).

### E — probe 0.2, run 2 (5 December 2026, 16:32 to 16:49 ET): no data, my error

- Probe 0.2 failed to load: a Lua syntax error in my code (line 58, `...` used inside an inner function). UE4SS skipped the mod, the game ran normally, and no log was written. The session's play was not recorded.
- Fixed in 0.2.1. **New check added before every install:** the script is now syntax-checked and run against simulated game data with a Lua interpreter (`texlua`) in my workspace. The simulated point-of-interest choice produced the expected line: event, choice, result, type, crew member, XP.

### E — probe 0.2.1, run 3 (5 December 2026, 16:51 to 16:56 ET ; log times are UTC): **decisions captured**

Point-of-interest choices recorded automatically, straight from the game's data (times ET):

| Time | Event | Option chosen | Result (game text) | Grade | Crew | XP |
| --- | --- | --- | --- | --- | --- | --- |
| 16:53:01 | Glaciated Planet | Send a shuttle to drill and retrieve resources from under the ice | The shuttle managed to extract some resources from beneath the ice. | Average | Tom Paris | 64 |
| 16:53:14 | Looted Wreckage | Use phasers to blast a path into hard-to-reach areas | We have salvaged a small supply of dilithium! | Excellent | Tuvok | 67 |
| 16:53:26 | Looted Wreckage | Use phasers to blast a path into hard-to-reach areas | Our mission has run into some trouble. | Bad | Carey | 0 |
| 16:53:48 | Slave Trader | Buy their freedom | All captives were purchased, Captain. Grateful for their freedom, they have chosen to join our crew. | Good | Neelix | 44 |
| 16:56:25 | Abandoned Vessel | Send a shuttle to breach the storage from outside and extract resources | The shuttle team managed to breach the storage and extract all resources. | Excellent | Tom Paris | 64 |
| 16:56:38 | Looted Wreckage | Focus on collecting information | We have completed resource collection. | Average | The Doctor | 53 |

Grades come from the game's own result scale (`ESTVResultType`: 0 Excellent, 1 Good, 2 Average, 3 Bad, 4 Terrible), read from the dump.

**Cross-check:** the "Bad" result at 16:53:26 was followed 5 seconds later by 5 crew becoming *Severely Injured* (crew condition notices). The outcome feed agrees with the decision record, without either being told about the other.

Also seen:
- Arrivals at points of interest (8), and a "Distress Signal – Ambush" event that opened with a single option and led to combat (combat finished at 16:56:06).
- Crew reports ("dilemma" screen): the text and the reporting officer are captured (e.g. Tuvok on entering Kazon space). The option chosen on this screen is **not yet captured**.
- Crew conditions are numeric codes; names taken from the dump (`ESTVCrewMemberCondition`: 3 Injured, 4 Severely Injured, 5 Quarterless, 7 Recruited, 11 Fatigued…).
- Noise to drop in the final logger: tech-tree refreshes (hit the 150-line cap), button/hover setup calls, and 36-crew housing bursts.

**Not yet tested:** bridge dialogue choices (none came up), research selection, building selection.
Run 3 log kept as `ue4ss-mod/probe-run3-2026-12-05.log`.

### Decision: more discovery play before building the logger (5 December 2026, 17:01 ET)

- **User's call:** run more probe sessions first to capture building rooms, bridge events and similar, rather than building the logger on guesses. Agreed: every hook confirmed by play is one less "unverified" item in the final logger.
- **New requirement raised by the user: capture overwrites of existing game saves.** Two layers planned:
  1. **Outside the game (recorder, independent of the mod):** for every save file that changes, record the slot, whether it's new, an overwrite or a deletion, and the file's size and SHA-256 fingerprint before and after; also keep a read-only versioned copy of the previous version, so an overwritten save is never lost. This is the audit-trail rule that a change must not obscure the earlier record, and it works even if the mod breaks after a game update. Cost is small (all 30 saves total 5.9 MB).
  2. **Inside the game (mod):** which screen and action caused the save (manual save, autosave, load, delete), to explain each file change.
- Probe 0.2.2 adds hooks for saving, loading and deleting, the main/pause menus, building and travel, and drops the tech-tree and button noise seen in run 3.

### E — probe 0.2.2, run 4 (5 December 2026, 17:03 to 17:18 ET)

**Newly captured:**
- Loading from the main menu (save slots listed and changed), autosaves triggered by quest lines (with the quest line's internal name, e.g. `BPQL_ShipEvent_Analysis_Paralysis`), and the on-screen "saving" notice: 7 notices, each shortly after a decision or event.
- Research: the research category being chosen (Crew tree), and research completing. The item's *name* didn't come through (`research=nil`); this needs a different way to read it.
- Building: the room management screen opening, rooms clicked, and 3 buildings completed. *Which* room and what was done isn't captured yet; the payload has read-only getters (`GetRoomType`, `GetUpgradeLevel`) for the logger.
- Waiting (1 cycle), pause menu, combat, 3 more planet choices (including a "Terrible" result at Falling Station).

**Not seen:** a manual save, bridge dialogue, travel to another sector, and the option picked on crew reports.

**Save-file finding (checked directly in the save folder):** campaign slot 04 keeps a **single** save file, `04_GX_STV_SaveGame_0000.sav`, which **is overwritten at every autosave**. Its last change (22:18:15 UTC) matches the last "saving" notice to the second, and a 2 KB index file (`GX_STV_SaveGame_0019.sav`) changes with it. So each autosave destroys the previous save. That confirms the user's concern and the need for file-level versioning in the recorder: keep every version, with fingerprint and time, and link each one to the in-game notice and decision that came before it.

### E — probe 0.2.2, run 5: campaign session (5 December 2026, 17:21 to 18:14 ET)

**Newly captured:**
- **Bridge, sector and away-mission dialogue:** every spoken line with its speaker (e.g. Janeway, "Gentlemen, welcome to *Voyager*…"), every choice offered with its text and requirements (e.g. "Scan for life signs [Requires: Sensor Array]", "Scan the Array [Success Chance: 95%]"), and the moment a choice is made (`OnOptionSelected`, carrying the chosen node's ID). 17 bridge, 10 sector and 23 away-mission choices.
- **Away missions:** crew selection with success chance, and the success/failure outcome with its narrative text.
- **Saves:** the on-screen save notice carries a flag that tells the two kinds apart: `true` = autosave (34 in this session), `false` = **manual save** (once, from the pause menu at 23:14:30 UTC). Each matches a save file's change time to the second.
- **Research:** browsing across the Crew, Combat, Engineering and Science trees, and the category chosen.
- Starting a new campaign from the main menu; mission log screens.

**Save-file finding (checked in the save folder):** the new campaign started in **profile 02**, which already held an older campaign from September. Its files were **overwritten**: `02_…_0000`, `02_…_0001` and `02_…_SaveGamePlayer_0000`. A new `02_…_0002` was also created. The older versions survive only in `save-backup-2026-12-05/`. This is a real case of the save-overwrite risk the user raised; the recorder's versioning would have kept them automatically.

**Still to solve in the logger (data is present, needs joining):**
- Dialogue: the chosen option's *text*. The choice event carries the node ID; the dialogue window holds the list of offered nodes and their buttons (`ChoiceNodes` and `Choices`), so the logger matches the ID to the button's text.
- Crew reports: the option picked.
- Which room was built or changed, and which research item: read from the outcome payloads' read-only getters.

**Discovery judged complete enough to build the logger (step 4).** Remaining gaps are joins on data already seen, not unknown screens.

## D4. Building version 0.2.0 (5 December 2026, from 18:18 ET)

**Decision (user):** discovery done; build the real logger and the save versioning.

| Part | What was built | Why |
| --- | --- | --- |
| **GameTrailLogger 0.1.0** (in-game mod) | One line per event: decisions, dialogue choices, crew reports, away missions, saves (autosave/manual), arrivals, combat, buildings, research, crew conditions (grouped), waiting | Only the hooks verified in probe runs 3–5, plus joins on data already seen |
| Text cleanup | Removes the game's rich-text tags and icon placeholders; codes become words from the game's own tables (grades, room types, crew conditions) | A readable record, still in the game's own words |
| Dialogue choice text | Matched by the chosen node's ID against the offered options; if that fails, the last highlighted option, **labelled as such** (`[matched]` / `[last highlighted]`) | The record says how each choice was identified, rather than hiding a guess |
| Dialogue lines | Off by default (`LOG_DIALOGUE_LINES`); the line each choice answered is kept with the choice | Avoids hundreds of lines per session (the user found one entry per click excessive) while keeping each decision's context |
| **Recorder 0.2.0**: activity bursts | One row per burst of input (2 s gap); clicks, scrolls, controller buttons and non-text keys named; text keys counted only | Agreed in D2: intent over individual clicks, and typed text can't be rebuilt |
| Recorder: game events | Reads the mod's log during the session; rows marked `game …` | Keeps the mod separate from the root-owned recorder, and the record says where each row came from |
| **Recorder: save versioning** | Every save change recorded as created / overwritten / deleted with SHA-256 before and after; every version copied read-only to `save-versions/`; each change linked to the game's own save notice (autosave, with the storyline that asked for it, or manual); changes made between sessions are reported at the next session start | The user's requirement after runs 4–5 showed autosaves overwrite the same file and a new campaign overwrote an old one |
| Safety | The root recorder ignores links in the user-writable save and game folders | Otherwise a planted link could copy a protected file into the user-readable archive |
| Viewer 0.2.0 | Session list shows decisions; "Show" filter (decisions, game events, input, saves, devices); save versions counted | Decisions are the project goal (D3) |

**Testing before delivery:**
- Mod: syntax-checked and run against simulated game objects with a Lua interpreter (`texlua`), covering every handler, the fallback for dialogue choices, and a handler error (caught and noted in the log rather than stopping the mod).
- Recorder: run against simulated input, a simulated mod log (including a half-written line), and real files in a test save folder: overwrite, creation, deletion, a change made between sessions, and a planted link (ignored).
- Viewer: summary counts and every "Show" filter checked on a recorded test session. The window itself wasn't opened (no display in the build environment).

**Still unverified until the first real session:** dialogue choice text by ID match, crew report choice, room type and level, combat won/ambush, research item name.

## E — session A with 0.2.0 (6 December 2026, 07:55 to 09:45 ET)

Logger output from the game's own log (`game-trail-events.log`): 353 events, no logger errors.

| Item | Result |
| --- | --- |
| Point-of-interest decisions | 38, with event, choice, result, grade, crew, XP. Verified |
| Event screens and options | 40. One option showed the game's placeholder `{ExternalText}`; now shown as "(text supplied by the game at run time)" |
| Dialogue choices | 65, with options offered and the line answered. **The chosen option was identified by the fallback (last highlighted) in all 65**; matching by node ID never succeeded |
| Crew reports | 12, officer and text. **Option chosen still not captured** |
| Away missions | 17, success/failure with chance and outcome text. Verified |
| Saves | 34 game notices (autosave with the storyline that asked for it; manual save). Verified |
| Buildings | 23, with room and level, e.g. "Bio Lab, level 2". Verified (new rooms report level 0) |
| Research | 9, item named by the game's internal tag, e.g. `Tech.Crew.ObservatoryLounge.ObservatoryLoungeLevel1` |
| Combat | 8, won/lost. Verified (no ambush seen) |
| Crew conditions | 39 grouped lines, e.g. "36 crew no longer Quarterless". Verified |
| Arrivals, waiting | 49 and 19. Verified |

**Why the node-ID match failed:** the dump shows the dialogue window's `ChoiceNodes` is a *map* from choice number (0-based) to dialogue node, not a list, so the 0.1.0 code never found a match.

**GameTrailLogger 0.1.1** (installed 6 December 2026, about 09:58 ET; copy in `ue4ss-mod/`):
- matches the selected node in the map and reads the button at that position, labelled `[matched]`; if the last highlighted option differs, both are recorded;
- research items in plain words with the tag kept, e.g. "Crew: Observatory Lounge Level 1 (Tech.Crew…)";
- the `{ExternalText}` placeholder explained.

Tested against simulated game data with `texlua` (map lookup, fallback, research names). Confirmed in play at the next session.

## E — session A, recorder side (viewer export, 6 December 2026, 10:06 ET)

The viewer opened and exported the session (`game-trail_2026-12-06_1006.csv`): 1,029 events from 07:55 to 09:45 ET.

| Item | Result |
| --- | --- |
| Viewer window | Opened and exported; first time the window was used (it couldn't be opened in the build environment) |
| Input bursts | 599 activity rows instead of one row per press; the Corsair mouse's clicks recorded despite its "keyboard" label; text keys counted, not named (e.g. "1 key (ESC) | 11 typing keys (not named)") |
| Save versioning | 63 overwrites, 4 creations, 1 deletion, each with SHA-256 before and after and the kept copy's name; each linked to the game's own notice, e.g. "game reported: autosave (requested by Sandbox Sector GeodesicFold)" |
| New campaign | Started in an **empty** profile (05) this time: recorded as new save files, with nothing overwritten |
| Game's way of saving | Sometimes the game deletes a save and writes it again a few seconds later, so the trail shows "deleted" then "created" rather than "overwritten". Both versions are kept |
| Baseline | "30 save files fingerprinted; 0 version(s) newly kept": all had been kept already by the first 0.2.0 session (5 December, evening) |

**Defect found by using the export:** the header line `# Filters: …; contains ""` was written as a quoted CSV cell because it contained quote marks, so it began with `"#` and a program reading the export didn't skip it as a header line. The same kind of header-quoting issue is already planned for the Linux viewer (0.9.3). **Fixed in viewer 0.2.1:** header lines are written as plain lines starting with `#`, never quoted; the filter text is shown in single quotes.

## Note: deliberate save erasures and overwrites (recorded 6 December 2026, 10:53 ET)

The user states that save erasures and overwrites during 5 and 6 December were **deliberate tests**, to see whether they appear in the audit trail, including the erasure of campaign profile 01 (found missing at 10:50 on 6 December). Recorded here so these changes are explained, and not left as unexplained findings. Game saves stand in for GMP data in this prototype; their preservation is not the goal in itself. Copies of profile 01 exist in `save-backup-2026-12-05/` and in the trail's `save-versions/`.

## Investigation: campaign #2 (slot 01) erased (6 December 2026, 10:50 to 11:09 ET)

- **Found (10:50):** slot 01's save files missing from the save folder. They existed at 18:14 on 5 December.
- **User's account (11:04):** campaign #1 near the end, victory this morning; campaign #2 mid-way, **not accessed this weekend**; campaign #3 repeatedly deleted and replayed.
- **Mapping from file evidence:** #1 = slot 00 (last saved 08:29 today, in the morning session); #3 = slot 02 (changed 08:42, 10:31, 10:37); #2 = slot 01 (last saved in September).
- **Game trail (viewer, Show: Save files, filter `01_GX`), found by the user:** all 7 slot-01 files deleted at **10:30:34 ET** (15:30:34 UTC), 62.6 s into a session, during the gate tests and the deleting and replaying of campaign #3:
  `01_GX_STV_SaveGamePlayer_0000.sav` (last fingerprint e3daf31885d6), `01_GX_STV_SaveGame_0000.sav` (bb38edf09cf4), `_0001` (c41bd2dd4c64), `_0002` (ee79ed4cab13), `_0003` (d23ce31ab793), `_0004` (1fae198ba38d), `_0005` (86c6f566f1be). Each row: "last version … is kept in the archive".
- **Conclusion:** campaign #2 was erased in the game at 10:30:34, most likely by mistake while deleting campaign #3 (slot 02's next save followed at 10:31:03). No data lost: every version is kept in the game trail's `save-versions` and in `save-backup-2026-12-05/`.
- **Corrective action already in place:** save protection (Game Access Control 0.2.0, installed 11:02) now locks all campaign slots; erasing a slot not checked out for play needs a signed approval.

## E — session B through the access gate (6 December 2026, 11:32 to 11:36 ET; logger 0.1.1)

Started through Game Access Control 0.2.1 with campaign #3 (slot 02) checked out. The user played, made event decisions, got an autosave and saved manually, and quit; the gate then showed campaign #3's last save as a minute earlier.

Logger, this session: 7 dialogue choices, **all identified directly (`[matched]`)**, which confirms the 0.1.1 fix (0 of 65 in session A); 3 event decisions; 1 crew report; 2 autosaves and 1 manual save; research named in plain words ("Engineering: 3").

**Known issue found:** one decision was logged with no event name or option ("Crew for Hire": `| chose: | result: The payment sealed the deal…`). The game's result text and grade came through, but the selected-option reference was empty for this event (also seen once on 5 December, "Scientists for Hire"). Both are "hire" events paid with dilithium, so this event type probably records the choice differently. Logged for a later logger version; the EVENT line just before it names the event and its options.

Still to cross-check against this session: the access trail (signed access, slot checked out, game started and closed, slots relocked) and the recorder's save versions, through the two viewers' exports.

## E — session B cross-check across the three trails (6 December 2026, 11:47 ET)

Exports: access trail (`access-trail_2026-12-06_1143.csv`, verified in the admin tool at 11:43:12: 55 events, chain, sequence and anchors intact) and game trail session B (`game-trail_2026-12-06_1143.csv`).

| Time (ET) | Access trail (POPOS1-GAC-01) | Game trail |
| --- | --- | --- |
| 11:32:18 | | session start (recorder) |
| 11:32:19 | …0049 game start allowed (vacation) | |
| 11:32:31 | …0050 campaign slot 02 checked out, 5 files unlocked | |
| 11:32:37 | …0051 game started | |
| 11:33:30 to 11:36:01 | | dialogue choices (all matched), decisions, crew report |
| 11:34:10, 11:35:26 | | autosaves: `02_GX_STV_SaveGame_0000.sav` overwritten, versions kept |
| 11:36:08 | | manual save: `02_GX_STV_SaveGamePlayer_0000.sav` overwritten, version kept |
| 11:36:20 | …0052 game closed; …0053 campaign slots locked (00: 14 files, 01: 0, 02: 5) | |
| 11:36:29 | | session end |

The two trails agree, written by separate programs. Earlier in the access trail: campaign #2's erasure (10:30:34, game trail) falls inside the session started at 10:29:53 (…0011) and closed at 10:39:33 (…0012).

**Findings:**
1. **Viewer 0.2.1 not yet installed:** session B's export still has the quoted filter header line (the fix from 10:06 needs the one-line `sudo install` command).
2. **Password length visible in the game trail.** The recorder starts its session when any process mentions the game, which includes the access gate, so the gate's password entry was recorded as an activity burst: "1 key (ENTER) | [n] typing keys" (count removed from this published copy). The characters are never recorded, but the length is. Fix for game trail 0.2.2: start the session only when the game's own program runs (as Game Access Control does), so nothing typed at the gate is recorded.

**Fix for finding 2, game trail 0.2.2 (6 December 2026, about 11:55 ET):** the recorder takes a new setting, `GAME_EXE` (the game's own program name as Proton shows it). When set, a session starts only when that program runs, so the gate's password prompt happens before the session. Tested against simulated processes: a launcher mentioning the game no longer starts a session; the game's program does.

## Build 0.3.0: event IDs for the governance review (7 December 2026, governance stage 5)

From the governance design plan (draft 3): reviews and verdicts must cite the exact decision, and the review runs on short windows during play.

- **Every row gets an event ID.** IDs follow the Event ID Standard 1.0 (source POPOS1-GIT-01, already registered as GIT). They are numbered without gaps across sessions, so the sequence lives in `/var/lib/game-trail/chain.json`, not in a session file.
- **Every row is hash-chained.** Each row carries the previous row's fingerprint and its own (SHA-256 over the row's fields in order, as in the standard). The first row with an ID, "event IDs started", records the genesis text. Sessions from before 0.3.0 keep no IDs and are left as they were.
- **Verification is on the command line.** `game-trail-view --verify` checks the sequence and the chain across every session. It needs sudo to read the session still being recorded.
- **A time window can be exported on the command line.** `game-trail-view --export --since ... [--until ...] [--decisions] [--out FILE]` writes the same `#` header lines as the viewer's export, plus an `event_id` column. `--decisions` keeps decisions and outcomes only, which is the review's input.
- **Dialogue options are logged as they're offered.** GameTrailLogger logs each option as it appears (`game dialogue offered`), not only with the choice. The mod still only listens.
- **Tests:** `python3 test/test_ids.py` checks, without root:
  - IDs across two sessions;
  - the genesis;
  - the chain intact;
  - an edited decision detected;
  - a removed row detected;
  - the window export (decisions only, from the session still being recorded, with IDs);
  - the sequence continuing after a restart.

  10 of 10 passed.


## Build 0.4.0: noticing software-made input (10 December 2026, AI-presence change C4)

From the AI-presence experiment (`ai-presence/METHOD-LOG.md`, pilot P2c, 19:23). Subject C's one-key virtual keyboard was recorded by the audit trail (`/dev/uinput` opened) but not by this trail. The code showed two causes:
1. a device counted as a keyboard only with the A and Z keys, and anything else was dropped without a record;
2. new devices were looked for every 2 s, and C's existed for about 1.5 s.

- **No device is dropped silently.** Any device with keys or buttons that isn't a full keyboard, mouse or controller is now **other input** (with its keys named) and is read. A device with no keys or buttons at all is noted once as "not read".
- **Virtual or physical.** Each device is marked from where the kernel places it (`/sys/devices/virtual/...` for software-made devices such as uinput), which a program can't choose, unlike its name and IDs.
- **Faster device check:** about every 0.5 s (every loop), instead of every 2 s.
- **"Decision without physical input".** A game decision or dialogue choice with no physical key press or click from 6 s before to 1 s after it (the game logs whole seconds) is flagged, with when the last physical and the last virtual input happened. Input injected through the display (X11 XTEST) makes no device at all, so this flag is the only place it can show.
  - Only times are kept for this, not keys. It works during a pause without recording what was pressed.
- **Tests:**
  - `python3 test/test_ai_presence.py`: 9 checks, including subject C's device and the decision window;
  - `python3 test/test_ids.py`: unchanged, 10 of 10.

  All passed in Claude's workspace (no real input devices there).
- **To be shown live:** a virtual device marked VIRTUAL on a real system, and a flag for a decision made without physical input.

**0.4.1 (10 December 2026, 19:50): wording fix found live in trial p3d.** The flag fired correctly on a decision made by a virtual mouse alone. But it described the virtual click as "-0.3 s before": the click came 0.3 s *after* the whole second the game logged. Such input is now described as "0.3 s after the logged second (the game logs whole seconds)". The test for it gives 10 of 10 in `test/test_ai_presence.py`; `test/test_ids.py` is unchanged, 10 of 10.
