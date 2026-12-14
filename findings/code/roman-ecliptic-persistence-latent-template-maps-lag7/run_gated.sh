#!/bin/sh
# Load-gated launcher: waits while 1-min load >= 40 (never starts at >=48), then runs the command at nice 19.
set -e
cd "$(dirname "$0")/../.."
while :; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  if [ $(echo "$L < 40" | bc) -eq 1 ]; then break; fi
  sleep 20
done
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$@"
