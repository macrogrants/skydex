#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_voidpz/01_audit.py
nice -n 19 ionice -c3 $PY code/muse_voidpz/02_voidpz.py
nice -n 19 ionice -c3 $PY code/muse_voidpz/03_figs.py
nice -n 19 ionice -c3 $PY code/muse_voidpz/04_checks.py
nice -n 19 ionice -c3 $PY code/muse_voidpz/05_summary.py
nice -n 19 ionice -c3 $PY code/muse_voidpz/06_draft.py
