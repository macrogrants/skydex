#!/bin/sh
# muse_1026flare: run from project root. 1 worker; gate rechecked per step.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
G="$PY code/muse_1026flare/gated_run.py"
$G $PY code/muse_1026flare/00_audit.py
$G $PY code/muse_1026flare/01_catalogue.py
$G $PY code/muse_1026flare/02_planted.py
$G $PY code/muse_1026flare/03_pixels.py
$G $PY code/muse_1026flare/03b_montage.py
$G $PY code/muse_1026flare/03c_visual.py
$G $PY code/muse_1026flare/04_cones.py
$G $PY code/muse_1026flare/04b_gaia_retry.py
$G $PY code/muse_1026flare/05_fig_entry.py
echo "ALL DONE"
