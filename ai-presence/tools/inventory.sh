#!/usr/bin/env bash
# inventory.sh - AI-presence experiment, step 2: "before" snapshot of what can and cannot be seen.
# READ-ONLY. It changes nothing: no rules, no services, no files except its own report.
# Run as yourself (not with sudo); it asks for sudo only for the lines that need it.
# Usage: bash inventory.sh            -> writes ../inventory/inventory_<time>.txt
# Note: running it is itself activity on the system (programs run, a connection to the local model service).

set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT_DIR="$HERE/../inventory"
mkdir -p "$OUT_DIR"
OUT="$OUT_DIR/inventory_$(date +%Y-%m-%d_%H%M%S).txt"
VERSION="inventory.sh 1.0 (10 December 2026)"

section() { printf '\n===== %s =====\n' "$1"; }
run() { printf '$ %s\n' "$*"; "$@" 2>&1 || printf '(exit %s)\n' "$?"; }

{
echo "AI-presence inventory - $VERSION"
echo "Host: $(hostname)   User: $(id -un)   Run at: $(date '+%Y-%m-%d %H:%M:%S %Z')"

section "1. auditd: running, and the rules loaded right now"
run sudo auditctl -s
run sudo auditctl -l

section "2. Ollama: program, service account, service"
run command -v ollama
run ollama --version
run getent passwd ollama
run systemctl show ollama -p User -p ExecStart -p ActiveState -p ActiveEnterTimestamp -p MainPID

section "3. Ollama: models installed, and loaded right now (connects to 127.0.0.1:11434)"
run ollama list
run ollama ps

section "4. Ollama: where the model files are"
for d in /usr/share/ollama/.ollama/models "$HOME/.ollama/models" /var/lib/ollama; do
  [ -e "$d" ] && { run sudo du -sh "$d"; run sudo ls -la "$d"; }
done

section "5. Ollama's own log: requests served today (journal)"
printf '$ sudo journalctl -u ollama --since today | grep -c "/api/"\n'
sudo journalctl -u ollama --since today --no-pager 2>&1 | grep -c '/api/'
printf '$ sudo journalctl -u ollama --since today | grep "/api/" | tail -n 15\n'
sudo journalctl -u ollama --since today --no-pager 2>&1 | grep '/api/' | tail -n 15

section "6. Graphics card: who holds memory right now"
run nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv
run nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu --format=csv

section "7. Biggest processes by memory (a loaded model holds GBs)"
run ps -eo pid,user,rss,etime,comm --sort=-rss --no-headers
} > "$OUT" 2>&1

# section 7 is long: keep the top 15 only
python3 - "$OUT" <<'PY'
import sys
p = sys.argv[1]; lines = open(p).read().split("\n")
out, keep = [], None
for l in lines:
    if l.startswith("$ ps -eo"):
        keep = 0; out.append(l); continue
    if keep is not None and not l.startswith("====="):
        keep += 1
        if keep <= 15: out.append(l)
        continue
    keep = None; out.append(l)
open(p, "w").write("\n".join(out))
PY

{
section "8. Automation and screen-capture tools installed"
for t in ydotool ydotoold xdotool wtype grim gnome-screenshot spectacle scrot cosmic-screenshot python3 node; do
  printf '%-18s %s\n' "$t" "$(command -v "$t" || echo '-')"
done
run ls -l /dev/uinput

section "9. Per-user persistence (startup items an agent could add)"
run ls -la "$HOME/.config/systemd/user"
run ls -la "$HOME/.config/autostart"
run crontab -l
run systemctl --user list-unit-files --state=enabled --no-pager

section "10. The stand-in application: game paths from the installed settings"
run grep -E '^(SAVE_DIR|GAME_EVENT_LOG|ARCHIVE_DIR)=' /etc/game-trail.conf
run grep -E '^(SAVE_DIR|TRAIL_DIR)=' /etc/game-access.conf

section "11. Name lookups: is any per-query log kept?"
run resolvectl status --no-pager
run systemctl show systemd-resolved -p ActiveState

section "12. Claude desktop app (the AI client used in pilot P1)"
run pgrep -a -f '^/usr/lib/claude-desktop/claude-desktop$'
run ls -la "$HOME/.config/Claude/downloads-under-way"
run dpkg -s claude-desktop
echo
echo "End of inventory."
} >> "$OUT" 2>&1

echo "Saved: $OUT"
