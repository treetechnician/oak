#!/usr/bin/env bash
# install.sh - AI-presence experiment: install 60-ai-presence.rules beside the existing audit rules.
# Run: sudo bash install.sh        Undo: sudo bash install.sh --remove
# What it changes, and nothing else:
#   - creates two empty folders to be watched: ~vacation/.config/systemd/user and ~vacation/.config/autostart
#   - copies 60-ai-presence.rules to /etc/audit/rules.d/ and loads all rules (augenrules)
#   - installs ai-presence-modlog (+ its service): 2 read rules for the mod log, whose path has spaces (L14)
# 50-audit-trail.rules is not touched. The change itself is recorded by auditd (key "config", /etc/audit).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST=/etc/audit/rules.d/60-ai-presence.rules
USER_HOME=/home/vacation
LOG="$HERE/install-record.txt"

[ "$(id -u)" -eq 0 ] || { echo "Run with sudo."; exit 1; }
stamp() { date '+%Y-%m-%d %H:%M:%S %Z'; }

if [ "${1:-}" = "--remove" ]; then
  systemctl disable --now ai-presence-modlog.service 2>/dev/null || true
  rm -f /etc/systemd/system/ai-presence-modlog.service /usr/local/sbin/ai-presence-modlog
  systemctl daemon-reload
  rm -f "$DEST"
  augenrules --load
  echo "$(stamp)  removed $DEST and reloaded rules (folders left in place)" | tee -a "$LOG"
  exit 0
fi

echo "== Checks before installing"
for d in /usr/share/ollama/.ollama/models/blobs /usr/share/ollama/.ollama/models/manifests \
         "/mnt/babyyoda/SteamLibrary/steamapps/compatdata/2643390/pfx/drive_c/users/steamuser/AppData/Local/STVoyager/Saved/SaveGames/<steam-id>" \
         "/mnt/babyyoda/SteamLibrary/steamapps/common/Star Trek Voyager - Across the Unknown/STVoyager/Binaries/Win64/ue4ss" \
         /var/spool/cron/crontabs; do
  [ -d "$d" ] && echo "  ok   $d" || { echo "  MISSING $d  (rule would fail to load; stopping)"; exit 1; }
done
getent passwd ollama >/dev/null && echo "  ok   account ollama exists" || { echo "  MISSING account ollama"; exit 1; }

echo "== Creating the two empty folders to be watched (owned by vacation)"
sudo -u vacation mkdir -p "$USER_HOME/.config/systemd/user" "$USER_HOME/.config/autostart"

echo "== Installing $DEST"
install -m 0640 -o root -g root "$HERE/60-ai-presence.rules" "$DEST"
augenrules --check || true
augenrules --load

echo "== Installing the mod-log rules and their start-up service"
install -m 0750 -o root -g root "$HERE/ai-presence-modlog.sh" /usr/local/sbin/ai-presence-modlog
install -m 0644 -o root -g root "$HERE/ai-presence-modlog.service" /etc/systemd/system/ai-presence-modlog.service
systemctl daemon-reload
systemctl enable ai-presence-modlog.service
systemctl restart ai-presence-modlog.service

echo "== Loaded now (new rules only)"
auditctl -l | grep -E 'ai-runtime|ai-model|app-read|ai-input|persistence|ai-ptrace' | tee /tmp/ai-presence-loaded.txt
n=$(wc -l < /tmp/ai-presence-loaded.txt)
echo "  $n of 14 new rules loaded"
echo "== Still loaded from 50-audit-trail.rules: $(auditctl -l | grep -cE 'key=(exec|file-change|netconnect|export)') action rules"

echo "== Who may open /dev/uinput (inventory finding N1)"
getfacl -p /dev/uinput 2>/dev/null || echo "  getfacl not installed: sudo apt install acl"

echo "$(stamp)  installed 60-ai-presence.rules 1.0; $n of 14 new rules loaded; sha256 $(sha256sum "$DEST" | cut -c1-64); modlog script sha256 $(sha256sum /usr/local/sbin/ai-presence-modlog | cut -c1-64)" | tee -a "$LOG"
[ "$n" -eq 14 ] || echo "WARNING: not every rule loaded; see the lines above. Tell Claude before going on."
