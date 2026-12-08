#!/usr/bin/env bash
# Install or update the Governance core G0.4.0 on Pop!_OS 24.04 (also updates Game Access Control's gate to 0.5.0,
# and installs a root-owned copy of the AI Review Summarizer for the review loop).
# Usage:  sudo bash install.sh --quality QUALITY_ACCOUNT
#   QUALITY_ACCOUNT: an existing account that will hold the Quality role (Starfleet Command). It must not be a
#   Data Owner or a System Administrator (separation of duties); the installer refuses such an account.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
QUALITY=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --quality) QUALITY="${2:-}"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 2 ;;
  esac
done
[[ $EUID -eq 0 ]] || { echo "Run with sudo: sudo bash install.sh --quality QUALITY_ACCOUNT"; exit 1; }
[[ -n "$QUALITY" ]] || { echo "Name the Quality account: sudo bash install.sh --quality QUALITY_ACCOUNT"; exit 1; }
id "$QUALITY" >/dev/null 2>&1 || { echo "No account called '$QUALITY'. Create it first (see README)."; exit 1; }
for g in data-owners trail-admins; do
  if id -nG "$QUALITY" | grep -qw "$g"; then
    echo "'$QUALITY' is in $g. Quality must be a separate person from Data Owners and System Administrators."; exit 1
  fi
done
QHOME="$(getent passwd "$QUALITY" | cut -d: -f6)"

echo "==> Roles (groups)"
getent group quality      >/dev/null || groupadd quality
getent group data-owners  >/dev/null || groupadd data-owners
getent group stv-players  >/dev/null || groupadd stv-players
getent group trail-admins >/dev/null || groupadd trail-admins
gpasswd -a "$QUALITY" quality >/dev/null
echo "   $QUALITY holds the Quality role. Data Owners: $(getent group data-owners | cut -d: -f4 | tr ',' ' ')"

echo "==> Password check service (PAM) and programs"
install -m 644 "$HERE/governance.pam" /etc/pam.d/governance
install -m 755 "$HERE/gov-daemon" /usr/local/sbin/gov-daemon
install -m 755 "$HERE/gov"        /usr/local/bin/gov
install -m 755 "$HERE/starfleet-panel" /usr/local/bin/starfleet-panel
install -m 755 "$HERE/gov-loop"        /usr/local/sbin/gov-loop
# The review loop runs the existing AI Review Summarizer as root, so it runs a root-owned copy, never the project folder's
install -d -m 755 /usr/local/lib/ai-review-summarizer/prompts
install -m 755 "$HERE/../ai-review-summarizer/summarize.py" /usr/local/lib/ai-review-summarizer/summarize.py
install -m 644 "$HERE/../ai-review-summarizer/prompts/"*.txt /usr/local/lib/ai-review-summarizer/prompts/
install -m 644 "$HERE/gov-loop.service" /etc/systemd/system/gov-loop.service
install -m 644 "$HERE/starfleet-panel.desktop" /usr/share/applications/starfleet-panel.desktop
dpkg -s python3-tk >/dev/null 2>&1 || apt-get install -y python3-tk >/dev/null
dpkg -s libnotify-bin >/dev/null 2>&1 || apt-get install -y libnotify-bin >/dev/null
if [[ -x /usr/local/bin/gac-gate && -f "$HERE/../game-access/gac-gate" ]]; then
  install -m 755 "$HERE/../game-access/gac-gate" /usr/local/bin/gac-gate      # 0.5.0: holds starts for unacknowledged orders
fi
if [[ ! -f /etc/governance.conf ]]; then
  sed -e "s|@ANCHOR_DIR@|$QHOME/governance-anchors|" -e "s|@ANCHOR_OWNER@|$QUALITY|" "$HERE/governance.conf" > /etc/governance.conf
  chmod 644 /etc/governance.conf
else
  echo "   Keeping the existing /etc/governance.conf"
fi
install -m 644 "$HERE/governance.service" /etc/systemd/system/governance.service

echo "==> Starting the governance service"
systemctl daemon-reload
systemctl enable governance >/dev/null
systemctl restart governance
for _ in $(seq 1 50); do [[ -S /run/governance/gov.sock ]] && break; sleep 0.2; done
systemctl enable gov-loop >/dev/null
systemctl restart gov-loop

echo "==> Recording this register's genesis in the Event ID registry"
REG="$HERE/../standards/event-id-registry.csv"
if [[ -f "$REG" ]] && ! grep -q '^source,POPOS1-GOV-01,' "$REG"; then
  GEN="$(python3 -c 'import csv; r=next(csv.DictReader(open("/var/log/governance/orders-register.csv"))); print(r["detail"].split("genesis text: ",1)[-1])')"
  echo "source,POPOS1-GOV-01,Governance core on POPOS1 (instance 01),First event $(date +%F),$(date +%F),approved,\"$GEN\"" >> "$REG"
  [[ -n "${SUDO_USER:-}" ]] && chown "$SUDO_USER": "$REG"
  echo "   $GEN"
fi

echo "==> Checks"
fails=0
check() { if ( set +o pipefail; eval "$2" ) >/dev/null 2>&1; then echo "   [PASS] $1"; else echo "   [FAIL] $1"; fails=$((fails+1)); fi; }
check "governance service running"        "systemctl is-active --quiet governance"
check "governance service starts at boot" "systemctl is-enabled --quiet governance"
check "socket ready"                      "test -S /run/governance/gov.sock"
check "register readable by root and administrators only" "test \"\$(stat -c %a /var/log/governance/orders-register.csv)\" = 640"
check "register verifies"                 "/usr/local/sbin/gov-daemon --verify"
check "$QUALITY holds the Quality role"   "id -nG $QUALITY | grep -qw quality"
check "$QUALITY is not a Data Owner"      "! id -nG $QUALITY | grep -qw data-owners"
check "$QUALITY is not an administrator"  "! id -nG $QUALITY | grep -qw trail-admins"
check "command-line tool installed"       "test -x /usr/local/bin/gov"
check "Starfleet Command panel installed" "test -x /usr/local/bin/starfleet-panel"
check "review loop running"               "systemctl is-active --quiet gov-loop"
check "summarizer copy for the loop (A0.3.0)" "grep -q 'VERSION = \"A0.3.' /usr/local/lib/ai-review-summarizer/summarize.py"
check "game trail viewer exports windows (0.3.0)" "/usr/local/bin/game-trail-view --verify >/dev/null 2>&1; grep -q 'VERSION = \"0.3.' /usr/local/bin/game-trail-view"
check "local model service running"       "systemctl is-active --quiet ollama"
check "launch gate holds for orders (0.5.0)" "! test -x /usr/local/bin/gac-gate || grep -q 'VERSION = \"0.5.' /usr/local/bin/gac-gate"
echo
if [[ $fails -eq 0 ]]; then
  echo "Done. Try:  gov orders"
else
  echo "$fails check(s) failed. Status: systemctl status governance"
fi
