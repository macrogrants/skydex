#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_voidgal/01_build.py
nice -n 19 ionice -c3 $PY code/muse_voidgal/02_stats.py
nice -n 19 ionice -c3 $PY code/muse_voidgal/02b_corrected.py
nice -n 19 ionice -c3 $PY code/muse_voidgal/03_figs.py
nice -n 19 ionice -c3 $PY code/muse_voidgal/04_checks.py
nice -n 19 ionice -c3 $PY code/muse_voidgal/05_summary.py
nice -n 19 ionice -c3 $PY code/muse_voidgal/06_draft.py
