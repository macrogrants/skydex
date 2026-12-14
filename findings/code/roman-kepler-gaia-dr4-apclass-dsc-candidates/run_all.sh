#!/bin/sh
# Sequential chain for muse_gaiadr4kepapclass. Run from project root on kurn.
# Per PLAN_BACKGROUND.md gates: start a step only while 1-min load <40;
# never start at >=48. If the gate is closed at a step boundary this script
# exits (rc 2) WITHOUT starting that step; rerun it later (caches resume).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
for s in 00_audit 01_tap 02_match 03_dedupe 04_pixel 05_cones 06_figs_tables 07_entry; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  echo "before $s load=$L"
  A=$(echo "$L" | cut -d. -f1)
  if [ "$A" -ge 40 ]; then echo "LOAD GATE CLOSED at $s (load $L >=40); not starting. Rerun later." >&2; exit 2; fi
  nice -n 19 ionice -c3 $PY code/muse_gaiadr4kepapclass/$s.py
done
echo "ALL DONE"
