#!/usr/bin/env bash
# Governance core G0.2.0 - the Windows Governance Console's SSH link to this PC (stage 3), for prototyping.
#
#   sudo bash remote-setup.sh --key governance-laptop-key.pub [--subnet 192.168.0.0/24]
#   sudo bash remote-setup.sh --remove
#
# What it does (Pop!_OS PC):
#   * updates the governance service to G0.2.0 (recognizes remote callers, records their address) and installs gov-relay;
#   * installs and turns on the SSH server, restricted to: the Data Owner and Quality accounts only, from the home
#     network only, key sign-in only (no passwords over SSH), no root, no forwarding of any kind;
#   * adds the laptop's public key to each Data Owner and Quality account, forced to run gov-relay and nothing else;
#   * if the firewall (ufw) is on, allows SSH from the home network only;
#   * prints this PC's address and SSH host key fingerprint, to check on the laptop.
# Safety: this opens a door. --remove closes it again (SSH server off, keys and relay removed).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DROPIN=/etc/ssh/sshd_config.d/11-governance-remote.conf
GAC_DROPIN=/etc/ssh/sshd_config.d/10-game-access-remote.conf
RELAY=/usr/local/bin/gov-relay
KEY="" SUBNET="" REMOVE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --key) KEY="$2"; shift 2 ;;
    --subnet) SUBNET="$2"; shift 2 ;;
    --remove) REMOVE=1; shift ;;
    *) echo "Unknown option: $1"; exit 2 ;;
  esac
done
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo."; exit 1; }
[ -f /etc/governance.conf ] || { echo "The governance core isn't installed (no /etc/governance.conf). Run install.sh first."; exit 1; }
SIGNERS="$( { getent group data-owners | cut -d: -f4; getent group quality | cut -d: -f4; } | tr ',' '\n' | grep -v '^$' | sort -u | tr '\n' ' ')"
[ -n "${SIGNERS// /}" ] || { echo "No one is in data-owners or quality."; exit 1; }

if [ "$REMOVE" -eq 1 ]; then
  rm -f "$DROPIN"
  for u in $SIGNERS; do h="$(getent passwd "$u" | cut -d: -f6)"; [ -f "$h/.ssh/authorized_keys" ] && sed -i '\#command="/usr/local/bin/gov-relay"#d' "$h/.ssh/authorized_keys"; done
  if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
    while ufw status numbered | grep -q "governance remote"; do
      yes | ufw delete "$(ufw status numbered | grep 'governance remote' | head -1 | sed 's/^\[ *\([0-9]*\)\].*/\1/')" >/dev/null || break
    done
  fi
  rm -f "$RELAY"
  if [ ! -f "$GAC_DROPIN" ]; then systemctl disable --now ssh.socket ssh.service >/dev/null 2>&1 || true; SSHMSG="SSH server off"; else SSHMSG="SSH server left on for Game Access Control's remote administration"; fi
  echo "Governance remote link removed: $SSHMSG, laptop keys and relay removed. The governance service stays installed."
  exit 0
fi

if [ -f "$GAC_DROPIN" ]; then
  echo "Game Access Control's remote administration is on ($GAC_DROPIN). Turn it off first, so only one set of SSH rules applies:"
  echo "  sudo bash ../game-access/remote-setup.sh --remove"
  exit 1
fi
[ -n "$KEY" ] && [ -f "$KEY" ] || { echo "Give the laptop's public key: --key FILE (governance-laptop-key.pub, made on the laptop)."; exit 1; }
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

echo "==> Governance service G0.2.0 and relay"
install -m 755 "$HERE/gov-daemon" /usr/local/sbin/gov-daemon
install -m 755 "$HERE/gov"        /usr/local/bin/gov
install -m 755 "$HERE/gov-relay"  "$RELAY"
systemctl restart governance
for _ in $(seq 1 50); do [[ -S /run/governance/gov.sock ]] && break; sleep 0.2; done

echo "==> SSH server"
command -v sshd >/dev/null || apt-get install -y openssh-server >/dev/null
cat > "$DROPIN" <<CONFEOF
# Governance core G0.2.0: the Governance Console's link only. Written by remote-setup.sh.
# Only Data Owners and Quality, only from the home network, only with a key; nothing but gov-relay can run.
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
chmod 644 "$DROPIN"
install -d -m 755 /run/sshd
sshd -t

echo "==> Laptop key for $SIGNERS(runs gov-relay only)"
LINE="restrict,command=\"$RELAY\" $PUB"
for u in $SIGNERS; do
  h="$(getent passwd "$u" | cut -d: -f6)"; ak="$h/.ssh/authorized_keys"
  install -d -m 700 -o "$u" -g "$u" "$h/.ssh"
  touch "$ak"; chown "$u:$u" "$ak"; chmod 600 "$ak"
  grep -qxF "$LINE" "$ak" || echo "$LINE" >> "$ak"
done

systemctl enable --now ssh >/dev/null 2>&1 || systemctl enable --now ssh.socket >/dev/null 2>&1
systemctl restart ssh >/dev/null 2>&1 || true
if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  ufw allow from "$SUBNET" to any port 22 proto tcp comment "governance remote" >/dev/null
  FW="ufw on: SSH allowed from $SUBNET only"
else
  FW="ufw off: SSH limited to $SUBNET by the SSH server itself"
fi

echo
echo "==> Checks"
fails=0
# Checks run without pipefail: grep -q stops reading at its first match, and sshd -T then gets a broken pipe,
# which pipefail would count as a failure even though the setting is right.
check() { if ( set +o pipefail; eval "$2" ) >/dev/null 2>&1; then echo "  PASS  $1"; else echo "  FAIL  $1"; fails=$((fails+1)); fi; }
FIRST="$(echo $SIGNERS | cut -d' ' -f1)"
check "governance service running"      "systemctl is-active --quiet governance"
check "governance service is G0.2.x"    "grep -q 'VERSION = \"G0.2.' /usr/local/sbin/gov-daemon"
check "register verifies"               "/usr/local/sbin/gov-daemon --verify"
check "relay installed"                 "test -x $RELAY"
check "SSH server running"              "systemctl is-active --quiet ssh || systemctl is-active --quiet ssh.socket"
check "SSH settings valid"              "sshd -t"
check "only signers, only from $SUBNET" "sshd -T -C user=$FIRST,host=x,addr=${SUBNET%/*} | grep -qi '^allowusers .*$FIRST@$SUBNET'"
check "no password sign-in over SSH"    "sshd -T -C user=$FIRST,host=x,addr=${SUBNET%/*} | grep -qi '^passwordauthentication no'"
check "no root sign-in over SSH"        "sshd -T | grep -qi '^permitrootlogin no'"
check "no forwarding over SSH"          "sshd -T -C user=$FIRST,host=x,addr=${SUBNET%/*} | grep -qi '^allowtcpforwarding no'"
for u in $SIGNERS; do
  check "laptop key for $u forced to the relay" "grep -qF 'command=\"$RELAY\"' $(getent passwd "$u" | cut -d: -f6)/.ssh/authorized_keys"
done
echo
echo "This PC:            $(hostname) at $(ip -4 -o addr show scope global | awk '{print $4}' | cut -d/ -f1 | head -1)"
echo "Allowed over SSH:   $SIGNERS"
echo "Home network:       $SUBNET ($FW)"
echo "SSH host key fingerprint (compare on the laptop):"
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
echo
if [ "$fails" -eq 0 ]; then echo "PASS - Governance Console link ready."; else echo "$fails check(s) failed."; exit 1; fi
