# Game Input Trail 0.3.0

An audit trail of your own play in **Star Trek: Voyager - Across the Unknown**, built on the same ideas as the audit trail project: recorded as it happens, attributed to a person, archived read-only, with a manifest and anchor copies.

It records **what you decided, not just what you pressed**: the game's own events (choices, results, dialogue, crew reports), your input as activity bursts, and every change to your save files, with each overwritten save kept.

## What it records

While the game is running, and only then:

| Recorded | How it appears |
| --- | --- |
| Session start and end | Game, player (the logged-in user who started it), recorder version |
| **Decisions** | Point-of-interest choices: event, option chosen, the game's result text, grade (Excellent to Terrible), crew member, XP |
| **Dialogue choices** | Bridge, sector, ship and away-mission conversations: the option chosen, the options offered, and the line it answered |
| Crew reports | The officer and the report text ("Captain, …") |
| Away missions | Success or failure, the crew's success chance, and the outcome text |
| Outcomes | Arrivals, combat (won/lost, ambush), buildings completed (room and level), research completed, crew condition changes (grouped, e.g. "5 crew Severely Injured"), waiting |
| **Saves** | The game's own notice (autosave, with the storyline that asked for it, or manual save), and every save **file** created, overwritten or deleted, with its SHA-256 fingerprint before and after |
| **Save versions** | A read-only copy of every version of every save, so an overwritten save is never lost |
| Input | One row per **activity burst** (inputs grouped between pauses of 2 s): clicks by button, scrolls, controller buttons and non-text keys (Esc, Space, F-keys…) by name, and letter, number and punctuation keys as a **count only** |
| Input devices | Every keyboard, mouse and controller present at the start, plus any connected or disconnected during play |
| Pauses | When you paused and resumed input recording |

Not recorded: mouse movement, stick positions, or which letter keys were pressed.

## How it works

Two parts, kept separate on purpose:

1. **The recorder** (a system service) runs outside the game. It reads the input devices passively, watches the save folder, and reads the mod's log. It writes everything into one read-only session file.
2. **The GameTrailLogger mod** runs inside the game through the UE4SS mod loader. It *listens* to the game's own functions and writes one line per event to `ue4ss/game-trail-events.log` in the game folder. Apart from the game's read-only "Get…" functions on outcome notices, it calls nothing, changes nothing and blocks nothing.

How the decision points were found, tested and chosen is recorded in `DECISIONS.md`.

Integrity notes:
- The recorder's own rows (input, devices, save fingerprints) come from root-owned code. The mod's lines come from inside the game and are only as trustworthy as the game process; they are marked `game …` in the record.
- Save fingerprints in the session file, the manifest and the anchors together show that a kept save version hasn't been changed since.
- The recorder ignores links planted in the save or game folders, so it can't be tricked into copying a protected file into the archive.

## Privacy: read this first

- The recorder sees **input from the whole computer** while the game runs, not just the game window. Text keys are only counted, never named, so typed words can't be rebuilt, but non-text keys and clicks are recorded by name.
- **Press Scroll Lock to pause** input recording, and again to resume. Game events and save changes are still recorded while paused.
- **Only you and root can read the archive.**
- **Use it on your own computer, for your own play.** If anyone else uses this computer, tell them it is running, or uninstall it.
- **Share example sessions, not your archive.** Check an export before you post it.

## Mod and licence notes

- UE4SS and the mod run inside the game. This is for personal, single-player use, and the mod stays private. Modding may conflict with the game's terms.
- A game update can break the mod. The recorder then still records input and saves, and its session notes say if the mod's log is missing.
- To turn UE4SS off: add `--disable-ue4ss` to the game's Steam launch options. To turn only the logger off: set `GameTrailLogger : 0` in `ue4ss/Mods/mods.txt`.
- Keep a backup of your saves before mod changes (one from 5 December 2026 is in `save-backup-2026-12-05/`).

## Install

Needs UE4SS already installed in the game folder (done 5 December 2026), with the Steam launch option `WINEDLLOVERRIDES="dwmapi=n,b" %command%`.

```bash
cd "/mnt/babyyoda/Projects/Audit Trail/game-trail"
sudo bash install.sh
```

The installer adds `python3-evdev` and `python3-tk`, finds the game's save and install folders, installs the GameTrailLogger mod (and switches the discovery probe off), starts the recorder, and ends with a PASS/FAIL check and a list of the input devices it can see.

## Use

1. Start the game from Steam as usual. Recording starts by itself within a couple of seconds.
2. Play. Press **Scroll Lock** to pause or resume input recording.
3. Quit the game. About 10 seconds later the session is closed, archived and added to the manifest.
4. Open **Game Input Trail** from the app menu. It shows:
   - sessions, with length, decisions, clicks and save changes;
   - a session summary: decisions, game events, save overwrites, input totals, devices;
   - every event, with **Show**: everything, decisions only, game events, input activity, save files, or devices; plus a text filter;
   - the input devices connected right now, refreshed every 5 seconds;
   - the data source, the number of save versions kept, and whether the manifest matches the latest anchor.
5. **Export CSV** or **Export text** saves the filtered view where you choose.

## Files

| File | Installed to | What it is |
| --- | --- | --- |
| `game-trail-recorder` | `/usr/local/sbin/` | The recorder (runs as a service) |
| `game-trail-view` | `/usr/local/bin/` | The viewer |
| `ue4ss-mod/GameTrailLogger/` | the game's `ue4ss/Mods/` | The in-game event logger |
| `ue4ss-mod/GameTrailProbe/`, `probe-run*.log` | not installed | Discovery probe and its test-session logs (kept as evidence) |
| `game-trail.service` | `/etc/systemd/system/` | Starts the recorder at boot |
| `game-trail.conf` | `/etc/game-trail.conf` | Game, folders, archive, anchors, pause key, burst gap, save versioning |
| `game-trail.desktop` | `/usr/share/applications/` | App menu entry |
| `install.sh`, `uninstall.sh` | | Install and remove |
| `DECISIONS.md` | | Design decisions and test records |

Archive (`/var/log/game-trail/`): one `session_<start>_to_<end>.csv` per session, `manifest.txt`, and `save-versions/` with every save version as `<save name>__<UTC time>__<fingerprint>.sav`. Anchors: `~/game-trail-anchors/manifest_<date>.txt`. If the computer loses power mid-game, the open session is closed and archived when the recorder next starts.

Save versions take about 0.2 MB each; a busy hour of autosaves is roughly 10 MB. Set `KEEP_SAVE_VERSIONS="no"` to record fingerprints only.

## Uninstall

`sudo bash uninstall.sh` stops and removes the recorder and viewer, and keeps the archive, save versions and anchors. The game mod is left in place; switch it off as above.

## Version history

- **0.3.0** (7 December 2026, governance stage 5): **event IDs.** Every row carries an event ID under the Event ID Standard 1.0 (source POPOS1-GIT-01). IDs are numbered without gaps across sessions, with a SHA-256 hash chain; `game-trail-view --verify` checks it. `game-trail-view --export --since "..." [--decisions]` exports a time window from the command line, including the session still being recorded (with sudo); this is the AI review's input during play. GameTrailLogger logs each dialogue option as it is offered (`game dialogue offered`), before the choice. Tests: `python3 test/test_ids.py`, 10 checks.

- **0.2.2** (6 December 2026): a session starts only when the game's own program runs (`GAME_EXE`), not when a launcher mentions the game; the access gate's password entry is no longer recorded, not even as a count of keys (session B showed its length).
- **0.2.1** (6 December 2026): viewer export header lines are written as plain `#` lines and never quoted (a filter containing a comma or quote mark made the header line start with a quote, so programs reading the export didn't recognize it as a header); GameTrailLogger 0.1.1: the chosen dialogue option is matched directly in the game's choice table, research items named in plain words, the game's `{ExternalText}` placeholder explained.
- **0.2.0** (5 December 2026): records the game's own events through the GameTrailLogger mod (decisions, dialogue choices, crew reports, away missions, outcomes, autosave/manual save); input as activity bursts with typing counted, not named; every save file change with SHA-256 fingerprints and a kept copy of every version; the viewer gains decision and save views.
- **0.1.0** (5 December 2026): first version. Records keys, clicks, scrolls, controller buttons, input devices and game saves, with a Scroll Lock pause, a read-only archive, a manifest and anchors, and a viewer.
