#!/bin/bash
# auto-test-run.sh <registry_md5> <m3_ask_md5> - runs the full 40-question
# retest once, detached. Called by auto-test-watch.sh when a watched file
# changed. Holds the lock for the whole run, so two tests never run at once.
# On completion it records the md5s it actually tested (the arguments) as the
# new state - so a file that changed mid-run triggers a follow-up test.
# Results: /home/muse/m3/auto-retest-<timestamp>.txt
M3=/home/muse/m3
LOG="$M3/auto-test.log"
LOCK="$M3/.auto-test.lock"
STATE="$M3/.auto-test-state"
REG_MD5="$1"
ASK_MD5="$2"

log() { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') [run] $*" >> "$LOG"; }

exec 9>"$LOCK"
if ! flock -n 9; then
  log "lock already held; another test is running; exiting"
  exit 0
fi

TS=$(date +%Y%m%d-%H%M%S)
OUT="$M3/auto-retest-$TS.txt"
HARNESS="/tmp/auto-retest-$TS.py"
sed -e "s|iteration-7-retest-results.txt|auto-retest-$TS.txt|g" \
    -e "s|ITERATION 7 RETEST - full suite|AUTO RETEST $TS - full suite|" \
    "$M3/m3_retest7.py" > "$HARNESS"

log "starting full retest (testing registry $REG_MD5, m3_ask $ASK_MD5); results -> $OUT"
python3 -u "$HARNESS" > "$M3/auto-retest-$TS.stdout.log" 2>&1
RC=$?
log "retest finished rc=$RC; results $OUT"
printf 'registry %s\nm3_ask %s\n' "$REG_MD5" "$ASK_MD5" > "$STATE"
log "state updated to tested hashes (registry $REG_MD5, m3_ask $ASK_MD5)"
rm -f "$HARNESS"
flock -u 9
exit $RC
