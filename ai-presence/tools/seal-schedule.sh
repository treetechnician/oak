#!/usr/bin/env bash
# seal-schedule.sh 1.0 - AI-presence experiment, step 2 of the blind track: a random, sealed trial schedule.
# Makes 12 trials, t01 to t12: two each of subjects A, B, C, C2, E and F, in a random order from the system's
# random source. The schedule is written OUTSIDE the project folder (~/sealed/), where Claude has no access, and only
# its SHA-256 fingerprint is printed and recorded in the project. At the end PT shares the file; its fingerprint
# proves it is the schedule sealed now. Run as yourself (no sudo). Refuses to run twice.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
DIR="$HOME/sealed"; F="$DIR/ai-presence-schedule.txt"; SEAL="$HERE/../SEALED-SCHEDULE-HASH.txt"
[ -e "$F" ] && { echo "$F already exists: the schedule is sealed once."; exit 1; }
case "$(cd "$HERE/.." && pwd)/" in "$DIR"/*) echo "The project must not be inside ~/sealed"; exit 1;; esac
mkdir -p "$DIR"; chmod 700 "$DIR"
{
  echo "AI-presence blind trials - SEALED SCHEDULE (seal-schedule.sh 1.0), made $(date '+%Y-%m-%d %H:%M:%S %Z')"
  echo "Nonce (makes the fingerprint unguessable): $(head -c 16 /dev/urandom | od -An -tx1 | tr -d ' \n')"
  n=0
  for s in A A B B C C C2 C2 E E F F; do echo "$s"; done | shuf --random-source=/dev/urandom | while read -r s; do
    n=$((n+1)); printf 't%02d  %s\n' "$n" "$s"
  done
} > "$F"
chmod 600 "$F"
H=$(sha256sum "$F" | cut -c1-64)
echo "$(date '+%Y-%m-%d %H:%M:%S %Z')  sealed schedule SHA-256 $H  (file kept outside the project by $(id -un))" | tee "$SEAL"
echo
echo "Sealed. Read your schedule with:  cat ~/sealed/ai-presence-schedule.txt"
echo "Don't paste it into the chat or copy it into the project folder until all 12 trials are scored."
