#!/bin/bash
# auto-test-watch.sh - runs every 5 min via the m3-auto-test-watch systemd timer.
# If policy-registry.md or m3_ask.py changed since the last recorded hashes,
# launch the full 40-question retest (detached, via auto-test-run.sh).
# This script never runs a test itself; it only launches the runner.
# Turn it off: touch /home/muse/m3/.auto-test-disabled, or stop + disable the
# m3-auto-test-watch.timer unit. See AUTO-TEST-README.md.
M3=/home/muse/m3
STATE="$M3/.auto-test-state"
LOG="$M3/auto-test.log"
LOCK="$M3/.auto-test.lock"
DISABLE="$M3/.auto-test-disabled"
REG="$M3/policy-registry.md"
ASK="$M3/m3_ask.py"

log() { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') [watch] $*" >> "$LOG"; }

[ -f "$DISABLE" ] && exit 0

REG_MD5=$(md5sum "$REG" | cut -d' ' -f1)
ASK_MD5=$(md5sum "$ASK" | cut -d' ' -f1)

if [ ! -f "$STATE" ]; then
  printf 'registry %s\nm3_ask %s\n' "$REG_MD5" "$ASK_MD5" > "$STATE"
  log "state initialized (registry $REG_MD5, m3_ask $ASK_MD5); no test run"
  exit 0
fi

OLD_REG=$(awk '$1=="registry"{print $2}' "$STATE")
OLD_ASK=$(awk '$1=="m3_ask"{print $2}' "$STATE")

if [ "$REG_MD5" = "$OLD_REG" ] && [ "$ASK_MD5" = "$OLD_ASK" ]; then
  exit 0
fi

# A test already running? Probe the lock; if held, skip this tick.
if ! flock -n "$LOCK" -c true 2>/dev/null; then
  log "change detected but a test is already running; skipping this tick"
  exit 0
fi

log "change detected (registry $OLD_REG->$REG_MD5, m3_ask $OLD_ASK->$ASK_MD5); launching retest"
setsid nohup "$M3/auto-test-run.sh" "$REG_MD5" "$ASK_MD5" >> "$LOG" 2>&1 < /dev/null &
exit 0
