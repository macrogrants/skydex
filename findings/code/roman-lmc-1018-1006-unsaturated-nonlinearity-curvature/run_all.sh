#!/bin/sh
# muse_lmcnonlin run_all: run from project root. 1 gated worker at a time
# (wait while 1-min load >=40, never start >=48), nice/ionice, threads=1.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
G="$PY code/muse_lmcnonlin/gated_run.py $PY"
cd "$(dirname "$0")/../.." 2>/dev/null || true
$G code/muse_lmcnonlin/00_audit.py
$G code/muse_lmcnonlin/01_build.py
$G code/muse_lmcnonlin/02_fetch_slim.py
$G code/muse_lmcnonlin/03_scan.py
$G code/muse_lmcnonlin/04_fit.py
$G code/muse_lmcnonlin/05_analyze.py
$G code/muse_lmcnonlin/06_planted.py
$G code/muse_lmcnonlin/07_pixels.py
$G code/muse_lmcnonlin/08_figs.py
$G code/muse_lmcnonlin/09_entry.py
