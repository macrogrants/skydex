#!/bin/sh
# Start the commands of a file (one per line, each run under nice/ionice in the background) one at a time, each only
# when the 1-minute load is below 28 and fewer than MAXP of this pipeline's python processes are running.
# (The load is read before every single start. During the run of 2026-12-12 the limit in force was 50; it was
# lowered to 28 at 03:45 UTC, after the last analysis worker of this search had finished.)
# usage: queue.sh <command file> [MAXP=6]
F="$1"; MAXP="${2:-6}"
cd "$(dirname "$0")/../.." || exit 1
while IFS= read -r cmd; do
  [ -z "$cmd" ] && continue
  while :; do
    L=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)
    N=$(ps -o args -u "$(id -un)" | grep -c "^[^ ]*python .*[c]ode/qsopair/0")
    [ "$L" -lt 28 ] && [ "$N" -lt "$MAXP" ] && break
    sleep 15
  done
  echo "$(date +%H:%M:%S) load $L n $N: $cmd"
  nohup nice -n 19 ionice -c3 sh -c "exec $cmd" > /dev/null 2>&1 &
  sleep 20
done < "$F"
