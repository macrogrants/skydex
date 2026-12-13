#!/bin/sh
# muse_bulgepn pipeline, in order. One gated worker at a time on kurn:
# check 1-minute load <27 before each launch (nothing >=32), nice/ionice, threads=1.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3 $PY code/muse_bulgepn/00_stepzero.py
nice -n 19 ionice -c3 $PY code/muse_bulgepn/01_simbad.py
# RULES.md frozen 2026-12-13 after 00/01 and before 02/03 counting (work/muse_bulgepn/RULES.md)
nice -n 19 ionice -c3 $PY code/muse_bulgepn/02_build.py
nice -n 19 ionice -c3 $PY code/muse_bulgepn/03_select.py
nice -n 19 ionice -c3 $PY code/muse_bulgepn/04_pixel.py
nice -n 19 ionice -c3 $PY code/muse_bulgepn/05_disposition.py
nice -n 19 ionice -c3 $PY code/muse_bulgepn/06_figures.py
nice -n 19 ionice -c3 $PY code/muse_bulgepn/07_make_entry.py
nice -n 19 ionice -c3 $PY code/muse_bulgepn/08_bundle.py
# staging dry run: sh skydex/muse_bulgepn/stage_muse_bulgepn.sh <scratch-checkout>
