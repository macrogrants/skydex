#!/bin/sh
# gated single-worker launcher. Usage: sh code/muse_m13flatpix/run_gated.sh <script.py> [args...]
# Task gates: wait while 1-min load >= 40 (poll every 60 s); never start at >= 48.
while :; do
  L1=$(cut -d" " -f1 /proc/loadavg)
  ok=$(awk -v l="$L1" "BEGIN{print (l<40)?1:0}")
  if [ "$ok" = "1" ]; then break; fi
  echo "load gate: load1=$L1 >= 40 at $(date -u +%FT%TZ), waiting 60s" >&2
  sleep 60
done
echo "load1=$L1 at $(date -u +%FT%TZ)" >&2
cd "$(dirname "$0")/../.." || exit 1
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$@"
