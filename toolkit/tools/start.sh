#!/bin/bash
# start W H ; waits until ready or failure
S=${CAVE_HOME:-$(cd "$(dirname "$0")/.." && pwd)}; rm -f $S/shots/log.txt
nohup "$(cd "$(dirname "$0")" && pwd)/launch.sh" $1 $2 > $S/work/client.log 2>&1 &
for i in $(seq 1 50); do sleep 1; grep -q "Failed to create backend" $S/work/client.log && { echo BACKEND FAIL; grep -A1 "Failed to create backend" $S/work/client.log|head -4; pkill -f KnotClient; exit 1; }
grep -q ready $S/shots/log.txt 2>/dev/null && { echo ready after ${i}s; exit 0; }; [ $i -gt 5 ] && ! pgrep -f KnotClient >/dev/null && { echo died; exit 1; }; done; echo still-loading
