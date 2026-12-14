#!/bin/sh
# gated single-worker launcher for muse_1026gain (RULES machine discipline).
# Usage: sh code/muse_1026gain/run_gated.sh <script.py> [args...]
# Brief gates: wait while 1-min load >= 40; never start at >= 48.
# Exit 99 = load >= 40 (relaunch later); exit 98 = load >= 48 (never start).
L1=$(cut -d' ' -f1 /proc/loadavg)
echo "load1=$L1 at $(date -u +%FT%TZ)" >&2
hard=$(awk -v l="$L1" 'BEGIN{print (l>=48)?1:0}')
if [ "$hard" = "1" ]; then echo "LOAD GATE HARD: $L1 >= 48, never start" >&2; exit 98; fi
ok=$(awk -v l="$L1" 'BEGIN{print (l<40)?1:0}')
if [ "$ok" != "1" ]; then echo "LOAD GATE: $L1 >= 40, waiting (not starting)" >&2; exit 99; fi
cd "$(dirname "$0")/../.." || exit 1
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  .venv/bin/python "$@"
