#!/bin/bash
# Gated pixel rerun: 1 worker, load<27 per field launch, nice/ionice, threads=1.
set -u
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for prog in 1062 1049 1084; do
  load1=$(cut -d" " -f1 /proc/loadavg)
  ok=$(awk -v l="$load1" "BEGIN{print (l<27)?1:0}")
  if [ "$ok" != "1" ]; then echo "GATE CLOSED load=$load1 prog=$prog $(date -u +%FT%TZ)" >> work/muse_sizeoutliers/results/pixel_rerun_log.txt; exit 3; fi
  echo "START prog=$prog load=$load1 $(date -u +%FT%TZ)" >> work/muse_sizeoutliers/results/pixel_rerun_log.txt
  nice -n 19 ionice -c3 .venv/bin/python code/muse_sizeoutliers/02_pixels.py $prog >> work/muse_sizeoutliers/results/pixel_rerun_log.txt 2>&1
  echo "END prog=$prog rc=$? $(date -u +%FT%TZ)" >> work/muse_sizeoutliers/results/pixel_rerun_log.txt
done
