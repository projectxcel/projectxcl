#!/usr/bin/env bash
# Runs the explorer's index update (eIquidus scripts/sync.js) from cron every minute.
# A run that hangs (e.g. its node restarted mid-update) is stopped after 5 minutes and
# a lock left by a dead run is cleared, so the next minute's run catches up by itself.
cd /root/explorer || exit 1
LOCK=tmp/index.pid
if [ -f "$LOCK" ]; then
  PID=$(cat "$LOCK" 2>/dev/null)
  if [ -z "$PID" ] || ! kill -0 "$PID" 2>/dev/null; then
    rm -f "$LOCK"                                   # dead run left its lock behind
  elif [ $(( $(date +%s) - $(stat -c %Y "$LOCK") )) -gt 300 ]; then
    kill "$PID"; sleep 3; kill -9 "$PID" 2>/dev/null; rm -f "$LOCK"   # stuck for 5+ minutes
  else
    exit 0                                          # a healthy run is still going
  fi
fi
timeout 300 /opt/node22/bin/node scripts/sync.js index update > /dev/null 2>&1
