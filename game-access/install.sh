#!/usr/bin/env bash
# Install or update Game Access Control 0.2.0 on Pop!_OS 24.04. Close the game first.
# Usage:  sudo bash install.sh --admin ADMIN_ACCOUNT
#   ADMIN_ACCOUNT: an existing account that will hold the Administrator role. It should be a separate account
#   from your everyday player account (separation of duties); the installer refuses the same account.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ADMIN=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --admin) ADMIN="${2:-}"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 2 ;;
  esac
done
[[ $EUID -eq 0 ]] || { echo "Run with sudo: sudo bash install.sh --admin ADMIN_ACCOUNT"; exit 1; }
[[ -n "$ADMIN" ]] || { echo "Name the administrator account: sudo bash install.sh --admin ADMIN_ACCOUNT"; exit 1; }
id "$ADMIN" >/dev/null 2>&1 || { echo "No account called '$ADMIN'. Create it first (see README)."; exit 1; }
PLAYER="${SUDO_USER:-}"
if [[ -n "$PLAYER" && "$PLAYER" == "$ADMIN" ]]; then
  echo "The administrator must be a different account from the one running this installer ($PLAYER)."
  echo "Separation of duties: the trail should show one account granting access to another."
  exit 1
fi
ADMIN_HOME="$(getent passwd "$ADMIN" | cut -d: -f6)"

echo "==> Packages"
dpkg -s python3-tk >/dev/null 2>&1 || apt-get install -y python3-tk

echo "==> Roles (groups)"
getent group stv-players  >/dev/null || groupadd stv-players
getent group trail-admins >/dev/null || groupadd trail-admins
getent group data-owners  >/dev/null || groupadd data-owners      # 0.4.0: the people responsible for the data files
gpasswd -a "$ADMIN" trail-admins >/dev/null
echo "   $ADMIN is an administrator. No one is a player yet: players get access through a request"
echo "   approved in the admin tool, so the first grant is signed and recorded."

echo "==> Password check service (PAM) and programs"
install -m 644 "$HERE/game-access.pam" /etc/pam.d/game-access
install -m 755 "$HERE/gac-daemon" /usr/local/sbin/gac-daemon
install -m 755 "$HERE/gac-gate"   /usr/local/bin/gac-gate
install -m 755 "$HERE/gac-admin"  /usr/local/bin/gac-admin
install -m 755 "$HERE/gac-relay"  /usr/local/bin/gac-relay
install -m 644 "$HERE/game-access-admin.desktop" /usr/share/applications/game-access-admin.desktop
if [[ ! -f /etc/game-access.conf ]]; then
  TRAIL_SAVES="$(grep -s '^SAVE_DIR=' /etc/game-trail.conf | cut -d= -f2- | tr -d '"')"
  sed -e "s|@ANCHOR_DIR@|$ADMIN_HOME/game-access-anchors|" -e "s|@ANCHOR_OWNER@|$ADMIN|" -e "s|@SAVE_DIR@|$TRAIL_SAVES|" \
      "$HERE/game-access.conf" > /etc/game-access.conf
  chmod 644 /etc/game-access.conf
else
  echo "   Keeping the existing /etc/game-access.conf"
fi
# Save protection (0.2.0): add the settings if this conf predates them
SAVE_DIR="$(grep -s '^SAVE_DIR=' /etc/game-trail.conf | cut -d= -f2- | tr -d '"')"
# Data owners (0.4.0): add the setting if this conf predates it
grep -q '^OWNERS_GROUP=' /etc/game-access.conf || printf '\n# Data owners (0.4.0): the only role that may decide on access to protected data files\nOWNERS_GROUP="data-owners"\n' >> /etc/game-access.conf
if ! grep -q '^SAVE_DIR=' /etc/game-access.conf; then
  cat >> /etc/game-access.conf <<CONF

# Save protection (added by the 0.2.0 installer): campaign slots are locked unless checked out at the gate
# or released by a signed approval. Q Trials slots (03, 04, 05) and the shared index file are never locked.
SAVE_DIR="$SAVE_DIR"
CAMPAIGN_SLOTS="00,01,02"
CONF
fi
if pgrep -f 'STVoyagerSteam-Win64-Shipping.exe' >/dev/null; then
  echo "The game is running. Close it first: the service locks the campaign saves when it starts."; exit 1
fi
install -m 644 "$HERE/game-access.service" /etc/systemd/system/game-access.service

echo "==> Starting the access service"
systemctl daemon-reload
systemctl enable game-access >/dev/null
systemctl restart game-access
sleep 1
for _ in $(seq 1 50); do [[ -S /run/game-access/gac.sock ]] && break; sleep 0.2; done

echo "==> Recording this trail's genesis in the Event ID registry"
REG="$HERE/../standards/event-id-registry.csv"
if [[ -f "$REG" ]] && ! grep -q '^source,POPOS1-GAC-01,' "$REG"; then
  GEN="$(python3 -c 'import csv; r=next(csv.DictReader(open("/var/log/game-access/access-trail.csv"))); print(r["detail"].split("genesis text: ",1)[-1])')"
  echo "source,POPOS1-GAC-01,Game access control on POPOS1 (instance 01),First event $(date +%F),$(date +%F),approved,\"$GEN\"" >> "$REG"
  [[ -n "$PLAYER" ]] && chown "$PLAYER": "$REG"
  echo "   $GEN"
fi

echo "==> Checks"
fails=0
check() { if eval "$2" >/dev/null 2>&1; then echo "   [PASS] $1"; else echo "   [FAIL] $1"; fails=$((fails+1)); fi; }
check "access service running"            "systemctl is-active --quiet game-access"
check "access service starts at boot"     "systemctl is-enabled --quiet game-access"
check "socket ready"                      "test -S /run/game-access/gac.sock"
check "trail readable by administrators only" "test \"\$(stat -c %a /var/log/game-access/access-trail.csv)\" = 640"
check "trail verifies"                    "/usr/local/sbin/gac-daemon --verify"
check "$ADMIN holds the Administrator role" "id -nG $ADMIN | grep -qw trail-admins"
check "data owner group exists"            "getent group data-owners"
check "$ADMIN is not a data owner"          "! id -nG $ADMIN | grep -qw data-owners"
check "launch gate installed"             "test -x /usr/local/bin/gac-gate"
check "admin tool installed"              "test -x /usr/local/bin/gac-admin"
SD="$(grep '^SAVE_DIR=' /etc/game-access.conf | cut -d= -f2- | tr -d '"')"
check "save folder set"                   "test -d \"$SD\""
check "campaign saves locked"             "lsattr \"$SD\"/0[0-2]_*.sav 2>/dev/null | awk '{print \$1}' | grep -q i"
check "Q Trials saves not locked"         "! lsattr \"$SD\"/0[3-5]_*.sav 2>/dev/null | awk '{print \$1}' | grep -q i"
echo
if [[ $fails -eq 0 ]]; then
  echo "Done. Next, in Steam: game Properties > Launch Options, set:"
  echo "   WINEDLLOVERRIDES=\"dwmapi=n,b\" gac-gate %command%"
  echo "IMPORTANT: from now on a game start that doesn't pass the gate is stopped (ENFORCE=stop)."
else
  echo "$fails check(s) failed. Status: systemctl status game-access"
fi
