#!/bin/bash
# muse_sizeoutliers pipeline as executed. RULES.md frozen 2026-12-12 17:25 UTC
# (Amendment A1 compact v2, A2 moments-box implementation fix).
# Load gate: check 1-min load <27 before EACH worker launch; cap 1 computing
# worker for the continuation; nice -n 19 ionice -c3; thread vars=1 in shell
# and at top of scripts before numpy/scipy import. Run via run_pixels_gated.sh
# for the pixel stage so the gate is re-checked per field.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
for prog in 1062 1049 1084; do
  load1=$(cut -d" " -f1 /proc/loadavg); awk -v l="$load1" "BEGIN{exit !(l<27)}" || { echo "load gate closed $load1" >&2; exit 3; }
  nice -n 19 ionice -c3 $PY code/muse_sizeoutliers/01_loci_select.py $prog
done
bash code/muse_sizeoutliers/run_pixels_gated.sh
nice -n 19 ionice -c3 $PY code/muse_sizeoutliers/04_sheets.py
nice -n 19 ionice -c3 $PY code/muse_sizeoutliers/03_known.py
nice -n 19 ionice -c3 $PY code/muse_sizeoutliers/03b_cand_sep.py
nice -n 19 ionice -c3 $PY code/muse_sizeoutliers/05_summary.py
# stage manually: bash skydex/muse_sizeoutliers/stage_muse_sizeoutliers.sh <scratch-checkout>
