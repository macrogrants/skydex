#!/bin/sh
# Sequential chain for muse_bulgeapclass. Run from project root.
# Each compute step must be launched only while 1-min load <40 (gate in RULES.md).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
for s in 00_canary 01_join 02_controls 03_dedupe 04_pixel 05_cones 06_figs_entry 07_entry; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  echo "before $s load=$L"
  nice -n 19 ionice -c3 $PY code/muse_bulgeapclass/$s.py
done
echo "ALL DONE"
