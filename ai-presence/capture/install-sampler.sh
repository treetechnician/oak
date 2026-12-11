#!/usr/bin/env bash
# install-sampler.sh - AI-presence experiment, C7: install the sampler as a service.
# Run: sudo bash install-sampler.sh        Undo: sudo bash install-sampler.sh --remove (keeps its records)
# Records: /var/log/ai-presence/sampler_YYYY-MM-DD.csv (root, readable by root only; read with sudo)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LOG="$HERE/install-record.txt"
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo."; exit 1; }
stamp() { date '+%Y-%m-%d %H:%M:%S %Z'; }
if [ "${1:-}" = "--remove" ]; then
  systemctl disable --now ai-presence-sampler.service 2>/dev/null || true
  rm -f /etc/systemd/system/ai-presence-sampler.service /usr/local/sbin/ai-presence-sampler
  systemctl daemon-reload
  echo "$(stamp)  removed ai-presence-sampler (records in /var/log/ai-presence kept)" | tee -a "$LOG"; exit 0
fi
install -m 0750 -o root -g root "$HERE/ai-presence-sampler.py" /usr/local/sbin/ai-presence-sampler
install -m 0644 -o root -g root "$HERE/ai-presence-sampler.service" /etc/systemd/system/ai-presence-sampler.service
install -d -m 0750 -o root -g root /var/log/ai-presence
systemctl daemon-reload
systemctl enable ai-presence-sampler.service
# restart, not "enable --now": --now does not replace a sampler that is already running (found 18:39, 10 Dec:
# 1.2 was installed at 18:19 but the 1.0 process kept running)
systemctl restart ai-presence-sampler.service
sleep 3
systemctl is-active ai-presence-sampler.service
echo "== First records"
tail -n 5 "/var/log/ai-presence/sampler_$(date +%Y-%m-%d).csv"
RUNNING=$(grep ',started,' "/var/log/ai-presence/sampler_$(date +%Y-%m-%d).csv" | tail -n 1 | sed -n 's/.*version \([0-9.]*\);.*/\1/p')
echo "$(stamp)  installed ai-presence-sampler $(python3 /usr/local/sbin/ai-presence-sampler --version | cut -d' ' -f2); running now: ${RUNNING:-unknown}; sha256 $(sha256sum /usr/local/sbin/ai-presence-sampler | cut -c1-64)" | tee -a "$LOG"
