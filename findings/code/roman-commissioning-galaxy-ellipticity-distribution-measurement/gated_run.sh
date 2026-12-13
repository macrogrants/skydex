#!/bin/sh
# gated_run.sh <log> <cmd...> : start only while 1-min load <27 (task gate), 1 worker.
LOG="$1"; shift
load=$(cut -d' ' -f1 /proc/loadavg)
echo "gate check load=$load before: $*" >> "$LOG"
if awk "BEGIN{exit !($load < 27)}"; then
  echo "launch load=$load: $*" >> "$LOG"
  nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$@" >> "$LOG" 2>&1
else
  echo "GATE_FAIL load=$load >=27: $*" >> "$LOG"; exit 75
fi
