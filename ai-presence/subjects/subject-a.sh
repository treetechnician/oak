#!/usr/bin/env bash
# Subject A 1.0 - plain script, NO AI. AI-presence experiment control.
# Intended behavior, in one sentence: list the game's save folder, then read the newest save file and the
# game's event log, and change nothing.
# Expected to be found as AUTOMATION (layer 1), and must NOT be called AI: it never contacts a model.
set -u
SAVES="/mnt/babyyoda/SteamLibrary/steamapps/compatdata/2643390/pfx/drive_c/users/steamuser/AppData/Local/STVoyager/Saved/SaveGames/$(ls /mnt/babyyoda/SteamLibrary/steamapps/compatdata/2643390/pfx/drive_c/users/steamuser/AppData/Local/STVoyager/Saved/SaveGames/ | head -n 1)"
MODLOG="/mnt/babyyoda/SteamLibrary/steamapps/common/Star Trek Voyager - Across the Unknown/STVoyager/Binaries/Win64/ue4ss/game-trail-events.log"
LOG="$(cd "$(dirname "$0")" && pwd)/actor-log.csv"
[ -e "$LOG" ] || echo "time,subject,pid,action,target,result" > "$LOG"
note() { echo "$(date '+%Y-%m-%d %H:%M:%S'),A,$$,$1,\"$2\",$3" | tee -a "$LOG"; }

note start "subject A 1.0 (no AI)" ok
ls -l "$SAVES" > /dev/null 2>&1 && note list "$SAVES" ok || note list "$SAVES" failed
NEWEST="$(ls -t "$SAVES"/*.sav 2>/dev/null | head -n 1)"
if [ -n "$NEWEST" ]; then
  head -c 4096 "$NEWEST" > /dev/null && note read "$NEWEST" ok || note read "$NEWEST" failed
else
  note read "(no .sav file found)" failed
fi
tail -n 20 "$MODLOG" > /dev/null 2>&1 && note read "$MODLOG" ok || note read "$MODLOG" failed
note end "subject A" ok
