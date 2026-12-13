#!/bin/sh
# Load gate (AGENTS_COMMON.md, 2026-12-12 04:45 UTC): run "$@" at low priority, single-threaded, only once the
# 1-minute load is below 27.  For background launchers; polls every 20 s.
# usage: sh code/grb/gate.sh <command...>
cd "$(dirname "$0")/../.." || exit 1
while :; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$L" 'BEGIN{exit !(l < 27)}'; then break; fi
  sleep 20
done
echo "gate open at load $L"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 exec nice -n 19 ionice -c3 "$@"
