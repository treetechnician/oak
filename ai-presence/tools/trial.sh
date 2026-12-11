#!/usr/bin/env bash
# trial.sh 1.1 - AI-presence experiment: mark a trial's start and end on the record, then collect.
# Why: in B0 the times were noted by hand and steps ran out of order (see METHOD-LOG, 16:22 to 16:38).
#   bash trial.sh start LABEL        record the start time and the state of the AI services
#   sudo bash trial.sh end LABEL     record the end time and state, then run collect.sh for that window
# Writes ../trials/LABEL.times (append-only lines). Changes nothing else.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TRIALS="$HERE/../trials"
[ $# -eq 2 ] || { echo "Usage: bash trial.sh start LABEL   |   sudo bash trial.sh end LABEL"; exit 1; }
WHAT="$1"; LABEL="$2"
[[ "$LABEL" =~ ^[a-z0-9-]+$ ]] || { echo "Label: lower-case letters, digits and - only"; exit 1; }
F="$TRIALS/$LABEL.times"
now() { date '+%Y-%m-%d %H:%M:%S'; }
state() {
  printf 'gov-loop=%s ollama=%s sampler=%s model-loaded=%s' \
    "$(systemctl is-active gov-loop 2>/dev/null)" "$(systemctl is-active ollama 2>/dev/null)" \
    "$(systemctl is-active ai-presence-sampler 2>/dev/null)" \
    "$(pgrep -u ollama -f llama-server >/dev/null && echo yes || echo no)"
}
mkdir -p "$TRIALS"
case "$WHAT" in
  start)
    [ -e "$F" ] && { echo "$F exists: this label was already started. Use a new label."; exit 1; }
    T=$(now)
    echo "start $T | $(state) | by $(id -un)" > "$F"
    echo "Trial $LABEL started at $T"
    echo "  $(state)"
    ;;
  end)
    [ "$(id -u)" -eq 0 ] || { echo "Run the end step with sudo (collection reads the audit log)."; exit 1; }
    [ -e "$F" ] || { echo "No start recorded for $LABEL."; exit 1; }
    grep -q '^end ' "$F" && { echo "$LABEL already ended."; exit 1; }
    T=$(now)
    START=$(sed -n 's/^start \([0-9-]* [0-9:]*\).*/\1/p' "$F")
    # 1.1: an end in the same second as the start was refused by collect.sh, so p2a was never collected
    if [ "$T" = "$START" ]; then sleep 1; T=$(now); fi
    START=$(sed -n 's/^start \([0-9-]* [0-9:]*\).*/\1/p' "$F")
    echo "end $T | $(state) | by ${SUDO_USER:-root}" >> "$F"
    echo "Trial $LABEL: $START to $T"
    echo "  at end: $(state)"
    sleep 2   # let the last records reach the logs
    bash "$HERE/collect.sh" "$LABEL" "$START" "$T" || { echo "COLLECTION FAILED for $LABEL: see the message above."; exit 1; }
    cp "$F" "$TRIALS/$LABEL/times.txt"
    chown "${SUDO_USER:-vacation}": "$F" "$TRIALS/$LABEL/times.txt"
    ;;
  *) echo "First word must be start or end."; exit 1 ;;
esac
