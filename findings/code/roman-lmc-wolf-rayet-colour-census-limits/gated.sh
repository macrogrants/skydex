#!/bin/sh
# Gated launcher for muse_lmcwr: run command only when 1-min load <27 (never >=32).
# Usage: gated.sh <logfile> <cmd...>
LOG="$1"; shift
while :; do
  L=$(cut -d" " -f1 /proc/loadavg)
  OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
  if [ "$OK" = "1" ]; then break; fi
  echo "gate closed load=$L $(date -u +%FT%TZ) waiting" >> "$LOG"
  sleep 20
done
echo "gate open load=$L $(date -u +%FT%TZ) launching: $*" >> "$LOG"
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$@" >> "$LOG" 2>&1
