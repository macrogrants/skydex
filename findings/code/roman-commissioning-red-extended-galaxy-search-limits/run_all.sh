#!/bin/sh
# muse_redextended: run in order from project root. Load gate <27 per worker (see RULES.md).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_redextended/00_calib.py
nice -n 19 ionice -c3 $PY code/muse_redextended/01_select.py
for p in 1062 1084 1049; do nice -n 19 ionice -c3 $PY code/muse_redextended/02_pixels.py $p; done
nice -n 19 ionice -c3 $PY code/muse_redextended/02b_reclassify.py
nice -n 19 ionice -c3 $PY code/muse_redextended/02c_regen_one.py
nice -n 19 ionice -c3 $PY code/muse_redextended/03_known.py
nice -n 19 ionice -c3 $PY code/muse_redextended/04_figures.py
nice -n 19 ionice -c3 $PY code/muse_redextended/05_bundle.py
