#!/usr/bin/env bash
# Game Access Control 0.3.x - remote administration from another computer on the home network.
#
#   sudo bash remote-setup.sh --key laptop-key.pub [--account NAME] [--subnet 192.168.0.0/24]
#     --account: whose key it is (an administrator or a data owner; default: the first administrator)
#   sudo bash remote-setup.sh --remove
#
# What it does (Pop!_OS PC):
#   * updates the access service to 0.3.0 (recognizes remote callers, records their origin) and installs gac-relay;
#   * installs and turns on the SSH server, restricted to: the administrator account only, from the home network
#     only, key sign-in only (no passwords over SSH), no root, no forwarding of any kind;
#   * adds the laptop's public key to the administrator account, forced to run gac-relay and nothing else;
#   * if the firewall (ufw) is on, allows SSH from the home network only;
#   * prints this PC's address and SSH host key fingerprint, to check on the laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CONF=/etc/game-access.conf
SSHD_DROPIN=/etc/ssh/sshd_config.d/10-game-access-remote.conf
RELAY=/usr/local/bin/gac-relay
KEY="" SUBNET="" REMOVE=0 ACCOUNT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --key) KEY="$2"; shift 2 ;;
    --subnet) SUBNET="$2"; shift 2 ;;
    --account) ACCOUNT="$2"; shift 2 ;;
    --remove) REMOVE=1; shift ;;
    *) echo "Unknown option: $1"; exit 2 ;;
  esac
done
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo."; exit 1; }
[ -f "$CONF" ] || { echo "Game Access Control isn't installed (no $CONF). Run install.sh first."; exit 1; }
ADMIN="$(getent group trail-admins | cut -d: -f4 | cut -d, -f1)"
[ -n "$ADMIN" ] || { echo "No administrator in group trail-admins."; exit 1; }
SIGNERS="$( { getent group trail-admins | cut -d: -f4; getent group data-owners | cut -d: -f4; } | tr ',' '\n' | grep -v '^$' | sort -u | tr '\n' ' ')"
ACCOUNT="${ACCOUNT:-$ADMIN}"
case " $SIGNERS " in *" $ACCOUNT "*) ;; *) echo "$ACCOUNT is neither an administrator nor a data owner."; exit 1 ;; esac
AHOME="$(getent passwd "$ACCOUNT" | cut -d: -f6)"
AK="$AHOME/.ssh/authorized_keys"

if [ "$REMOVE" -eq 1 ]; then
  rm -f "$SSHD_DROPIN"
  for u in $SIGNERS; do h="$(getent passwd "$u" | cut -d: -f6)"; [ -f "$h/.ssh/authorized_keys" ] && sed -i '\#command="/usr/local/bin/gac-relay"#d' "$h/.ssh/authorized_keys"; done
  if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
    ufw status numbered | grep "game-access remote admin" >/dev/null && \
      yes | ufw delete "$(ufw status numbered | grep 'game-access remote admin' | head -1 | sed 's/^\[ *\([0-9]*\)\].*/\1/')" >/dev/null || true
  fi
  rm -f "$RELAY"
  systemctl disable --now ssh.socket ssh.service >/dev/null 2>&1 || true
  echo "Remote administration removed: SSH server off, laptop keys and relay removed. The access service stays installed."
  exit 0
fi

[ -n "$KEY" ] && [ -f "$KEY" ] || { echo "Give the laptop's public key: --key FILE (the .pub file made on the laptop)."; exit 1; }
PUB="$(head -1 "$KEY" | tr -d '\r')"
case "$PUB" in
  ssh-ed25519\ *|ecdsa-sha2-*\ *|ssh-rsa\ *) ;;
  *) echo "That doesn't look like an SSH public key (expected a line starting with ssh-ed25519)."; exit 1 ;;
esac
if [ -z "$SUBNET" ]; then
  SUBNET="$(ip -4 route show scope link | awk '/proto kernel/ && $1 ~ /\// {print $1; exit}')"
fi
case "$SUBNET" in
  192.168.*|10.*|172.1[6-9].*|172.2[0-9].*|172.3[01].*) ;;
  *) echo "Home network not recognized ('$SUBNET'). Give it with --subnet, e.g. --subnet 192.168.0.0/24"; exit 1 ;;
esac
if pgrep -f "STVoyager" >/dev/null; then echo "Close the game first."; exit 1; fi

echo "==> Access service 0.3.0 and relay"
install -m 755 "$HERE/gac-daemon" /usr/local/sbin/gac-daemon
install -m 755 "$HERE/gac-admin"  /usr/local/bin/gac-admin
install -m 755 "$HERE/gac-relay"  "$RELAY"
systemctl restart game-access

echo "==> SSH server"
if ! command -v sshd >/dev/null; then
  apt-get install -y openssh-server >/dev/null
fi
cat > "$SSHD_DROPIN" <<CONFEOF
# Game Access Control 0.3.0: remote administration only. Written by remote-setup.sh.
# Only administrators and data owners, only from the home network, only with a key; nothing but gac-relay can run.
AllowUsers $(for u in $SIGNERS; do printf '%s@%s ' "$u" "$SUBNET"; done)
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
AllowTcpForwarding no
AllowStreamLocalForwarding no
AllowAgentForwarding no
X11Forwarding no
PermitTunnel no
PermitUserEnvironment no
CONFEOF
chmod 644 "$SSHD_DROPIN"
install -d -m 755 /run/sshd      # made by the ssh service when it starts; sshd -t needs it now
sshd -t

echo "==> Laptop key for $ACCOUNT (runs gac-relay only)"
install -d -m 700 -o "$ACCOUNT" -g "$ACCOUNT" "$AHOME/.ssh"
touch "$AK"; chown "$ACCOUNT:$ACCOUNT" "$AK"; chmod 600 "$AK"
LINE="restrict,command=\"$RELAY\" $PUB"
grep -qxF "$LINE" "$AK" || echo "$LINE" >> "$AK"

systemctl enable --now ssh >/dev/null 2>&1 || systemctl enable --now ssh.socket >/dev/null 2>&1
systemctl restart ssh >/dev/null 2>&1 || true

if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  echo "==> Firewall: SSH from $SUBNET only"
  ufw allow from "$SUBNET" to any port 22 proto tcp comment "game-access remote admin" >/dev/null
  FW="ufw on: SSH allowed from $SUBNET only"
else
  FW="ufw off: SSH limited to $SUBNET by the SSH server itself"
fi

echo
echo "==> Checks"
fails=0
check() { if eval "$2" >/dev/null 2>&1; then echo "  PASS  $1"; else echo "  FAIL  $1"; fails=$((fails+1)); fi; }
check "access service running"                 "systemctl is-active --quiet game-access"
check "access service is 0.3.x"                 "grep -q 'VERSION = \"0.3.' /usr/local/sbin/gac-daemon"
check "trail verifies"                          "/usr/local/sbin/gac-daemon --verify"
check "relay installed"                         "test -x $RELAY"
check "SSH server running"                      "systemctl is-active --quiet ssh || systemctl is-active --quiet ssh.socket"
check "SSH settings valid"                      "sshd -t"
check "only signers, only from $SUBNET"         "sshd -T -C user=$ACCOUNT,host=x,addr=${SUBNET%/*} | grep -qi '^allowusers .*$ACCOUNT@$SUBNET'"
check "no password sign-in over SSH"            "sshd -T -C user=$ACCOUNT,host=x,addr=${SUBNET%/*} | grep -qi '^passwordauthentication no'"
check "no root sign-in over SSH"                "sshd -T | grep -qi '^permitrootlogin no'"
check "no forwarding over SSH"                  "sshd -T -C user=$ACCOUNT,host=x,addr=${SUBNET%/*} | grep -qi '^allowtcpforwarding no'"
check "laptop key forced to the relay"          "grep -qF 'command=\"$RELAY\"' $AK"
echo
echo "This PC:            $(hostname) at $(ip -4 -o addr show scope global | awk '{print $4}' | cut -d/ -f1 | head -1)"
echo "Key for:            $ACCOUNT ($(id -nG "$ACCOUNT" | tr ' ' '\n' | grep -E '^(trail-admins|data-owners)$' | tr '\n' ' '))"
echo "Allowed over SSH:   $SIGNERS"
echo "Home network:       $SUBNET ($FW)"
echo "SSH host key fingerprint (compare on the laptop):"
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
echo
if [ "$fails" -eq 0 ]; then echo "PASS - remote administration ready."; else echo "$fails check(s) failed."; exit 1; fi
