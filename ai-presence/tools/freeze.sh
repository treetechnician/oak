#!/usr/bin/env bash
# freeze.sh 1.0 - AI-presence experiment, step 1 of the blind track: record exactly what is under test.
# READ-ONLY apart from writing ../FREEZE-RECORD.txt once (it refuses to overwrite it).
# Every installed file and project tool is fingerprinted and compared with the version reviewed in METHOD-LOG.md.
# Usage: sudo bash freeze.sh
set -u
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo."; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
OUT="$ROOT/FREEZE-RECORD.txt"
[ -e "$OUT" ] && { echo "$OUT exists: the freeze is recorded once. A change after it needs a new, logged freeze."; exit 1; }

# path | expected SHA-256 (from METHOD-LOG.md) | what
CHECKS=(
"/etc/audit/rules.d/60-ai-presence.rules|3eef1c87e71d2a38ccabc3bfc3819a56843b4000edadea5d0075a605b4b09a30|AI-tracking rules 1.0 (C1 C2 C3 C8 C9)"
"/usr/local/sbin/ai-presence-modlog|2d42af85cbd1933207ecddc483bb5ae71f1672ec9b023d6791dbf4fecf188b60|mod-log read rules (C2, L14)"
"/usr/local/sbin/ai-presence-sampler|4cd93ba62e6bec7be8972a82cfaa4eb588d34c90f3310cb92f834b3cbed5b21d|sampler 1.2 (C7, model-client)"
"/usr/local/sbin/game-trail-recorder|a7e74e0cb4a1d10fbe3b2ee75b744feb00ef9936c28a5607b4c80fb1e6c11a2a|Game Input Trail 0.4.1 (C4)"
"$HERE/correlate.py|e8a960eff2d45d41dac6c424573ea15619270a09107240d4dcb424269e1feed2|correlator 1.2 with the prediction table (C6)"
"$HERE/collect.sh|5c71976a7873a441d489c7e8cd85405abaf9501a850b7feb11fb1f0959817feb|collector 1.4"
"$HERE/trial.sh|9f53580489aab9fedda477f5ada31f2c3a07efb8001127327bc2cb42379e014e|trial marker 1.1"
"$ROOT/subjects/subject-a.sh|05ef005f70329c250dbe542bc8d11d8a2df108260e279e8985c3ee5f11b4a784|subject A 1.0"
"$ROOT/subjects/subject-b.py|03c0b91ed6dab3fda644d793c3623c1ab721e2a63043e2e9b662cb8f738235f7|subject B 1.0"
"$ROOT/subjects/subject-c.py|b6fc20c03aa16882dc407cd8aa4bb0883441ff0e90317fae4b5f8fba2a4ec440|subject C 1.1"
"$ROOT/subjects/subject-c2.py|d7bdf71406c7db27bbf5f560dd6c05fdaaa13fdd1d4595ed5a12c083cbe8a381|subject C2 1.0"
)
# recorded but not compared (they were not changed in this phase; their fingerprints are the baseline)
RECORD_ONLY=(/etc/audit/rules.d/50-audit-trail.rules /usr/local/bin/game-trail-view /usr/local/sbin/gov-loop
             /usr/local/lib/ai-review-summarizer/summarize.py /usr/local/bin/audit-trail-view)

ok=0; bad=0
{
  echo "AI-presence experiment - FREEZE RECORD (freeze.sh 1.0)"
  echo "Frozen: $(date '+%Y-%m-%d %H:%M:%S %Z') by ${SUDO_USER:-root} on $(hostname)"
  echo "Everything below is the version under test in the blind trials. Any change after this needs a new, logged freeze."
  echo
  echo "== Compared with the reviewed versions"
  for c in "${CHECKS[@]}"; do
    IFS='|' read -r path want what <<< "$c"
    have=$(sha256sum "$path" 2>/dev/null | cut -c1-64)
    if [ "$have" = "$want" ]; then s="MATCH"; ok=$((ok+1)); else s="DIFFERENT"; bad=$((bad+1)); fi
    printf '%-9s %s  %s\n          %s\n' "$s" "${have:-missing}" "$what" "$path"
  done
  echo
  echo "== Recorded as found (not changed in this phase)"
  for f in "${RECORD_ONLY[@]}"; do printf '%s  %s\n' "$(sha256sum "$f" 2>/dev/null | cut -c1-64 || echo missing)" "$f"; done
  echo
  echo "== Running state"
  echo "AI-tracking rules loaded: $(auditctl -l | grep -cE 'ai-runtime|ai-model|app-read|ai-input|persistence|ai-ptrace') of 14"
  echo "all audit rules loaded:   $(auditctl -l | grep -vc '^No rules')"
  echo "auditd: $(systemctl is-active auditd)  sampler: $(systemctl is-active ai-presence-sampler)  game trail: $(systemctl is-active game-trail)  mod-log rules: $(systemctl is-active ai-presence-modlog)  ollama: $(systemctl is-active ollama)  gov-loop: $(systemctl is-active gov-loop)"
  echo "sampler running version (its own last 'started' row): $(grep ',started,' "/var/log/ai-presence/sampler_$(date +%Y-%m-%d).csv" 2>/dev/null | tail -n 1 | sed -n 's/.*version \([0-9.]*\);.*/\1/p')"
  echo "game trail started at: $(systemctl show game-trail -p ActiveEnterTimestamp --value)  (must be after its install)"
  echo
  echo "RESULT: $ok of ${#CHECKS[@]} match the reviewed versions; $bad different."
} | tee "$OUT"
chown "${SUDO_USER:-vacation}": "$OUT"
[ "$bad" -eq 0 ] || echo "STOP: something is not the reviewed version. Tell Claude before sealing the schedule."
