#!/bin/bash
# Runs the lines of a job file (each: arguments for D3_jointfit.py) with at most MAXW workers of this launcher; before each start
# it reads the 1-minute load and starts only below 27 (ceiling of 2026-12-12 04:45 UTC); a job whose json exists is skipped.
# usage: D3_run_gated.sh <jobfile> [MAXW]
cd "$(dirname "$0")/../.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
MAXW=${2:-6}; mkdir -p work/satellite/D/fits work/satellite/logs
while read -r fx fy tag rest; do
  [ -z "$tag" ] && continue; [ -e work/satellite/D/fits/$tag.json ] && continue
  until [ "$(jobs -rp | wc -l)" -lt "$MAXW" ] && [ "$(awk '{print ($1<27)}' /proc/loadavg)" = 1 ]; do sleep 15; done
  nice -n 19 ionice -c3 .venv/bin/python code/satellite/D3_jointfit.py $fx $fy $tag $rest > work/satellite/logs/D3_$tag.log 2>&1 &
  sleep 5
done < "$1"
wait; echo "all done"
