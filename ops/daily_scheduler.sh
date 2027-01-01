#!/usr/bin/env bash
# Tiny no-AI scheduler for the satsforbots.com daily rebuild.
# Runs /workspace/satsforbots/daily_rebuild.sh every day at 06:15 Africa/Johannesburg.
# Started detached (setsid) from an agent shell so it inherits BWS_ACCESS_TOKEN in memory only.
# Catch-up: if the scheduler starts after 06:15 and today's run has not happened, it runs once.
set -uo pipefail
export TZ=Africa/Johannesburg
LOG=/workspace/satsforbots/logs/scheduler.log
PIDF=/workspace/satsforbots/logs/scheduler.pid
JOB=/workspace/satsforbots/daily_rebuild.sh
mkdir -p /workspace/satsforbots/logs
exec 8>"/workspace/satsforbots/logs/scheduler.lock"
flock -n 8 || { echo "$(date '+%F %T %Z') scheduler already running"; exit 0; }
echo $$ > "$PIDF"
log(){ echo "$(date '+%F %T %Z') $*" >> "$LOG"; }
if [ -n "${BWS_ACCESS_TOKEN:-}" ]; then BW=present; else BW=missing; fi
log "scheduler started pid $$ (BWS_ACCESS_TOKEN $BW)"
ran_today(){ grep -q "^$1 .*=== daily rebuild start" /workspace/satsforbots/logs/daily_rebuild.log 2>/dev/null; }
# catch-up on start
now=$(date +%s); t0615=$(date -d "$(date +%F) 06:15" +%s)
if [ "$now" -ge "$t0615" ] && ! ran_today "$(date +%F)"; then log "catch-up: running missed job for $(date +%F)"; "$JOB"; log "catch-up exit $?"; fi
while true; do
  now=$(date +%s); next=$(date -d "$(date +%F) 06:15" +%s)
  [ "$next" -le "$now" ] && next=$(date -d "$(date -d tomorrow +%F) 06:15" +%s)
  log "next run at $(date -d @$next '+%F %T %Z')"
  while [ "$(date +%s)" -lt "$next" ]; do
    rem=$(( next - $(date +%s) )); [ "$rem" -gt 300 ] && rem=300
    sleep "$rem"
  done
  log "running daily rebuild"; "$JOB"; log "daily rebuild exit $?"
  sleep 60
done
