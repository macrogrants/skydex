#!/bin/bash
# Start one analysis worker only when the 1-minute load is below the gate (AGENTS_COMMON.md, 2026-12-12 04:45 UTC: below 27).
# Usage: gated.sh <logfile> <command...>
log="$1"; shift
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
while :; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" 'BEGIN{exit !(l<27)}'; then break; fi
  sleep 30
done
echo "started $(date -u +%FT%TZ) at load $l" > "$log"
exec nice -n 19 ionice -c3 "$@" >> "$log" 2>&1
