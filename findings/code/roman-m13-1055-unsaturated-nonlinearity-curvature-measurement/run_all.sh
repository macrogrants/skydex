#!/bin/bash
# muse_m13nonlin run_all: run from project root on kurn. 1 gated worker at a time
# (wait while 1-min load >=40, never start >=48), nice/ionice, threads=1.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
G="$PY code/muse_m13nonlin/gated_run.py $PY"
$G code/muse_m13nonlin/00_audit.py
$G code/muse_m13nonlin/00b_counts.py
$G code/muse_m13nonlin/01_build.py
$G code/muse_m13nonlin/02_fit.py
$G code/muse_m13nonlin/03_measure.py
$G code/muse_m13nonlin/04_pixels.py
$G code/muse_m13nonlin/05_figs.py
$G code/muse_m13nonlin/06_entry.py
echo "ALL_DONE outputs in work/muse_m13nonlin; draft in skydex/muse_m13nonlin"
