#!/usr/bin/env bash
# Remove the Governance core programs and service. Keeps the register, state, anchors, groups and accounts.
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Run with sudo: sudo bash uninstall.sh"; exit 1; }
systemctl disable --now governance 2>/dev/null || true
rm -f /etc/systemd/system/governance.service /usr/local/sbin/gov-daemon /usr/local/bin/gov /etc/pam.d/governance
systemctl daemon-reload
echo "Removed. Kept: /var/log/governance (the register), /var/lib/governance, /etc/governance.conf, anchors and groups."
