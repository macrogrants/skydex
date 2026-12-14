#!/bin/sh
# Gated launcher: wait while 1-min load >=40, never start at >=48.
# Usage: sh gated.sh <logfile> <command...>
LOG="$1"; shift
while :; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  HI=$(printf %s "$L" | cut -d. -f1)
  echo "$(date -u +%FT%TZ) load=$L gate-check" >> "$LOG"
  if [ "$HI" -ge 48 ]; then echo "load >=48, refusing to start" >> "$LOG"; exit 3; fi
  if [ "$HI" -lt 40 ]; then break; fi
  sleep 30
done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 "$@" >> "$LOG" 2>&1
