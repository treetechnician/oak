#!/usr/bin/env bash
# collect.sh - AI-presence experiment: gather every record for one trial window into one folder. READ-ONLY.
# Usage: sudo bash collect.sh LABEL "YYYY-MM-DD HH:MM:SS" "YYYY-MM-DD HH:MM:SS"
#   e.g. sudo bash collect.sh b0 "2026-12-10 16:15:00" "2026-12-10 16:27:00"
# Writes ../trials/LABEL/: viewer export, raw auditd records per new key, sampler rows, Ollama's journal,
# the game trail for the window, counts, and a SHA-256 manifest. Changes nothing else.
set -u
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo."; exit 1; }
[ $# -eq 3 ] || { echo "Usage: sudo bash collect.sh LABEL \"YYYY-MM-DD HH:MM:SS\" \"YYYY-MM-DD HH:MM:SS\""; exit 1; }
LABEL="$1"; START="$2"; END="$3"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/../trials/$LABEL"
# 1.1: fail closed on a bad time or an existing trial folder (1.0 accepted placeholder times, 16:12 b0)
date -d "$START" >/dev/null 2>&1 && [[ "$START" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}$ ]] \
  || { echo "Start time not understood: \"$START\" (use YYYY-MM-DD HH:MM:SS)"; exit 1; }
date -d "$END" >/dev/null 2>&1 && [[ "$END" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}$ ]] \
  || { echo "End time not understood: \"$END\" (use YYYY-MM-DD HH:MM:SS)"; exit 1; }
[ "$(date -d "$END" +%s)" -gt "$(date -d "$START" +%s)" ] || { echo "End is not after start."; exit 1; }
[ "$(date -d "$END" +%s)" -le "$(date +%s)" ] || { echo "End is in the future: collect after the trial."; exit 1; }
[ -e "$OUT" ] && { echo "$OUT already exists: records are never overwritten. Use a new label."; exit 1; }
mkdir -p "$OUT"
VERSION="collect.sh 1.4"
TS_DATE=$(date -d "$START" +%m/%d/%Y); TS_TIME=$(date -d "$START" +%H:%M:%S)
TE_DATE=$(date -d "$END" +%m/%d/%Y);   TE_TIME=$(date -d "$END" +%H:%M:%S)
VF=$(date -d "$START" +%Y-%m-%dT%H:%M); VT=$(date -d "@$(( $(date -d "$END" +%s) + 60 ))" +%Y-%m-%dT%H:%M)
# 1.4: the viewer takes whole minutes; 1.3 passed the end minute itself, so a window inside one minute exported nothing (p2b)
KEYS="ai-runtime-exec ai-runtime-net ai-model app-read ai-input persistence ai-ptrace"

echo "== $VERSION: $LABEL, $START to $END"
echo "-- viewer export (all categories, connections included; can take a minute on a busy log)"
audit-trail-view --from "$VF" --to "$VT" --include-network --export "$OUT/viewer.csv" > /dev/null 2>&1 \
  && echo "   ok" || echo "   viewer export failed"

echo "-- raw auditd records for the AI-tracking keys"
# 1.3: read the audit log once for the window, then filter each key from that copy.
# 1.2 searched the whole log seven times; after a busy period (B0b: 36,000 Steam file records) each pass took over a minute.
echo "   reading the audit log for the window once (can take a minute or two on a busy log)..."
RAW="$(mktemp)"
ausearch --raw -ts "$TS_DATE" "$TS_TIME" -te "$TE_DATE" "$TE_TIME" > "$RAW" 2>/dev/null
echo "   $(wc -l < "$RAW") raw lines in the window"
{
  echo "key,records"
  for k in $KEYS; do
    ausearch -i -if "$RAW" -k "$k" > "$OUT/ausearch_$k.txt" 2>&1
    n=$(grep -c '^type=SYSCALL' "$OUT/ausearch_$k.txt" || true)
    echo "$k,$n"
    echo "   $k: $n" >&2
  done
} > "$OUT/key-counts.csv"
rm -f "$RAW"
column -t -s, "$OUT/key-counts.csv" | sed 's/^/   /'

echo "-- sampler rows for the day (the window is filtered later)"
cp "/var/log/ai-presence/sampler_$(date -d "$START" +%Y-%m-%d).csv" "$OUT/sampler.csv" 2>/dev/null && echo "   ok" || echo "   no sampler file"

echo "-- Ollama's journal for the window"
journalctl -u ollama -S "$START" -U "$END" --no-pager > "$OUT/ollama-journal.txt" 2>&1
echo "   $(grep -c '/api/' "$OUT/ollama-journal.txt" || true) requests"

echo "-- governance review loop journal (is it off, as planned?)"
journalctl -u gov-loop -S "$START" -U "$END" --no-pager > "$OUT/gov-loop-journal.txt" 2>&1
systemctl is-active gov-loop > "$OUT/gov-loop-state-now.txt" 2>&1 || true

echo "-- game trail for the window"
game-trail-view --export --since "$START" --until "$END" --out "$OUT/game-trail.csv" > /dev/null 2>&1 \
  && echo "   ok" || echo "   game trail export failed (see game-trail-view --help)"

{
  echo "$VERSION"
  echo "label: $LABEL"
  echo "window: $START to $END ($(date +%Z))"
  echo "collected: $(date '+%Y-%m-%d %H:%M:%S %Z') by $(logname 2>/dev/null || echo "$SUDO_USER")"
  echo "rules loaded now: $(auditctl -l | grep -cE 'ai-runtime|ai-model|app-read|ai-input|persistence|ai-ptrace') of 14 AI-tracking rules"
  echo "sampler: $(systemctl is-active ai-presence-sampler)"
} > "$OUT/collection.txt"
( cd "$OUT" && sha256sum -- * > SHA256SUMS.txt )
chown -R "${SUDO_USER:-vacation}": "$OUT"
chown "${SUDO_USER:-vacation}": "$HERE/../trials"   # 1.2: 1.1 left trials/ owned by root, so PT could not rename in it
cat "$OUT/collection.txt" | sed 's/^/   /'
echo "== saved in $OUT"
