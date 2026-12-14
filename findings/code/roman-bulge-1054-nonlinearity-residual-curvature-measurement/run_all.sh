#!/bin/sh
# muse_bulgenonlin pipeline, in order. Each step is a single gated worker
# (wait while 1-min load >=40, never start at >=48, threads=1, nice/ionice inside gated_run.py).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
G=".venv/bin/python code/muse_bulgenonlin/gated_run.py"
$G .venv/bin/python code/muse_bulgenonlin/00_audit.py
$G .venv/bin/python code/muse_bulgenonlin/01_measure.py
$G .venv/bin/python code/muse_bulgenonlin/01b_amended.py
$G .venv/bin/python code/muse_bulgenonlin/02_rematch.py
$G .venv/bin/python code/muse_bulgenonlin/03_figs.py
$G .venv/bin/python code/muse_bulgenonlin/04_entry.py
echo "ALL DONE"
