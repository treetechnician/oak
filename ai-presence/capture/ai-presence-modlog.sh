#!/usr/bin/env bash
# ai-presence-modlog.sh - load (or remove) the read rules for the game's mod log.
# Part of the AI-presence experiment (C2). Rules files can't name a path containing spaces (L14),
# so these two rules are loaded with auditctl directly, where the path is one argument.
# Run at every start by ai-presence-modlog.service, after auditd has loaded the rules files.
# Same filters as the save-folder rule: people's sessions and the model account only, so the
# Game Input Trail recorder (a root service that reads this log constantly) is left out.
set -u
LOG_FILE="/mnt/babyyoda/SteamLibrary/steamapps/common/Star Trek Voyager - Across the Unknown/STVoyager/Binaries/Win64/ue4ss/game-trail-events.log"
ACTION="-a"; WORD="added"
[ "${1:-}" = "--remove" ] && { ACTION="-d"; WORD="removed"; }

if [ ! -e "$LOG_FILE" ]; then
  echo "ai-presence-modlog: mod log not found (drive not mounted?): $LOG_FILE" >&2
  exit 1
fi
auditctl "$ACTION" always,exit -S all -F path="$LOG_FILE" -F perm=r -F "auid>=1000" -F "auid!=unset" -k app-read
auditctl "$ACTION" always,exit -S all -F path="$LOG_FILE" -F perm=r -F uid=ollama -k app-read
echo "ai-presence-modlog: 2 read rules $WORD for the mod log"
# Note: "augenrules --load" clears every rule (50-audit-trail.rules starts with -D), including these two.
# After any reload, run: sudo systemctl restart ai-presence-modlog
