#!/bin/sh
# muse_1026nonlin pipeline in order. Run from project root on kurn.
# Gated: wait while 1-min load >= 40, never start >= 48, 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric environment.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_1026nonlin/gated_run.py \
  "$PY code/muse_1026nonlin/00_audit.py" \
  "$PY code/muse_1026nonlin/01_build.py" \
  "$PY code/muse_1026nonlin/02_measure.py" \
  "$PY code/muse_1026nonlin/03_figs.py" \
  "$PY code/muse_1026nonlin/04_entry.py"
echo "run_all done"
