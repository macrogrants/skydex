#!/bin/sh
# muse_lmcsmooth pipeline (wave-9). Run from the project root.
# 1 computing worker; each stage re-checks the 1-minute load gate itself
# (abort at >=35) and everything runs nice -n 19 ionice -c3 with
# single-threaded library env vars set inside every script.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3 $PY code/muse_lmcsmooth/01_inventory.py
nice -n 19 ionice -c3 $PY code/muse_lmcsmooth/02_detect.py
nice -n 19 ionice -c3 $PY code/muse_lmcsmooth/03_inject.py
nice -n 19 ionice -c3 $PY code/muse_lmcsmooth/05_tier2.py
nice -n 19 ionice -c3 $PY code/muse_lmcsmooth/04_catalog.py
nice -n 19 ionice -c3 $PY code/muse_lmcsmooth/06_summary.py
nice -n 19 ionice -c3 $PY code/muse_lmcsmooth/07_make_entry.py
