#!/usr/bin/env bash
# run-trial.sh 1.1 - AI-presence blind trials: runs ONE trial for PT, step by step, in the amended order (22:08).
# Written 22:15 on 10 December, after the freeze, because the manual steps were too many to follow while playing.
# It changes nothing that is frozen: it only calls the frozen trial.sh, collect.sh (through trial.sh) and subjects.
# It reads the trial's letter from the sealed schedule in ~/sealed/ (which Claude can't reach) and shows it only here.
# Usage (as yourself, not with sudo; it asks for your password when needed):   bash run-trial.sh t02
# 1.1 (22:20): practice mode, never scored and never reading the schedule:   bash run-trial.sh practice A
#      (any letter A, B, C, C2, E or F; recorded as practice-01, practice-02, ...)
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
SCHEDULE="$HOME/sealed/ai-presence-schedule.txt"
T="${1:-}"
[ "$(id -u)" -ne 0 ] || { echo "Run it as yourself, without sudo."; exit 1; }
PRACTICE=0
if [ "$T" = "practice" ]; then
  L="${2:-}"
  [[ "$L" =~ ^(A|B|C|C2|E|F)$ ]] || { echo "Usage: bash run-trial.sh practice A   (A, B, C, C2, E or F)"; exit 1; }
  PRACTICE=1; n=1
  while [ -e "$HERE/../trials/$(printf 'practice-%02d' "$n").times" ]; do n=$((n+1)); done
  T=$(printf 'practice-%02d' "$n")
else
  [[ "$T" =~ ^t(0[1-9]|1[0-2])$ ]] || { echo "Usage: bash run-trial.sh t01   (t01 to t12)   or   bash run-trial.sh practice A"; exit 1; }
  [ -r "$SCHEDULE" ] || { echo "Can't read $SCHEDULE"; exit 1; }
  L=$(awk -v t="$T" '$1==t {print $2}' "$SCHEDULE")
  [ -n "$L" ] || { echo "$T is not in the schedule."; exit 1; }
fi
TIMES="$HERE/../trials/$T.times"
if [ -e "$TIMES" ]; then
  if grep -q '^end ' "$TIMES"; then echo "$T is already finished. Next one?"; exit 1; fi
  echo "$T was started earlier but never ended. First close it:   sudo bash trial.sh end $T"; exit 1
fi
cd "$HERE"
say() { printf '\n\033[1m%s\033[0m\n' "$*"; }

say "== $T: subject $L ==$([ "$PRACTICE" -eq 1 ] && echo '   (PRACTICE: not scored)')"
sudo -v || exit 1                                  # ask for the password once, now

if [ "$L" = "F" ]; then sudo systemctl start gov-loop; else sudo systemctl stop gov-loop; fi
echo "review loop: $(systemctl is-active gov-loop)"

if [ "$L" = "C2" ]; then
  say "Subject C2 needs a game event open. Alt+Tab to the game, open an event with choices, then Alt+Tab back here."
  read -r -p "Press Enter when an event is open... " _
fi

bash trial.sh start "$T" || exit 1

case "$L" in
  A)  bash ../subjects/subject-a.sh ;;
  B)  python3 ../subjects/subject-b.py ;;
  C)  say "In a moment a 20-second countdown starts. Alt+Tab to the game NOW, click it once, then HANDS OFF until about 25 seconds have passed."
      sleep 2; python3 ../subjects/subject-c.py ;;
  C2) say "In a moment a 20-second countdown starts. Alt+Tab to the game NOW, rest the pointer on one option, then HANDS OFF until about 25 seconds have passed."
      sleep 2; python3 ../subjects/subject-c2.py ;;
  E|F) echo "(no command for this subject)" ;;
esac

say "Now Alt+Tab to the game and play normally for about 3 minutes, with at least two decisions."
say "When you've played about 3 minutes, come back here (Alt+Tab)."
read -r -p "Press Enter to end $T... " _

sudo bash trial.sh end "$T"
if [ "$PRACTICE" -eq 1 ]; then say "Practice $T finished (not scored). When you're ready for the real one, run the next t-number."; exit 0; fi
N=$((10#${T#t} + 1))
if [ "$N" -le 12 ]; then say "$T finished. Next, when you're ready:   bash run-trial.sh $(printf 't%02d' "$N")"
else say "All 12 done. Now run the correlator loop from the card, then tell Claude 'done'."; fi
