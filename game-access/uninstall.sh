#!/usr/bin/env bash
# Remove Game Access Control. Keeps the access trail, state, anchors and the two groups (records are never deleted here).
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Run with sudo"; exit 1; }
systemctl disable --now game-access 2>/dev/null || true
rm -f /etc/systemd/system/game-access.service /usr/local/sbin/gac-daemon /usr/local/bin/gac-gate \
      /usr/local/bin/gac-admin /usr/share/applications/game-access-admin.desktop /etc/pam.d/game-access
systemctl daemon-reload
echo "Removed. Kept: /var/log/game-access (trail, anchors), /var/lib/game-access, /etc/game-access.conf,"
echo "the groups stv-players and trail-admins, and the administrator's game-access-anchors folder."
echo "Remove 'gac-gate' from the game's Steam launch options, or the game won't start."
