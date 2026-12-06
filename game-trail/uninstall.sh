#!/usr/bin/env bash
# Remove Game Input Trail. Keeps the archive (/var/log/game-trail) and anchors (~/game-trail-anchors).
set -euo pipefail
if [[ $EUID -ne 0 ]]; then echo "Run with sudo: sudo bash uninstall.sh" >&2; exit 1; fi
systemctl disable --now game-trail.service 2>/dev/null || true   # an open session is archived as it stops
rm -f /etc/systemd/system/game-trail.service /usr/local/sbin/game-trail-recorder /usr/local/bin/game-trail-view \
      /usr/share/applications/game-trail.desktop /etc/game-trail.conf
systemctl daemon-reload
update-desktop-database /usr/share/applications 2>/dev/null || true
echo "Removed. Kept: /var/log/game-trail (sessions, manifest, save versions) and your game-trail-anchors folder."
echo "The GameTrailLogger game mod is left in place. To switch it off, set 'GameTrailLogger : 0' in the game's"
echo "ue4ss/Mods/mods.txt, or add --disable-ue4ss to the game's Steam launch options to turn off UE4SS entirely."
echo "Delete those too with: sudo rm -r /var/log/game-trail ~/game-trail-anchors"
