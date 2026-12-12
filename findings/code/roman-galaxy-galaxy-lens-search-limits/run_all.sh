#!/bin/sh
# muse_lensedgal pipeline, in order. Run from the project root, 1 worker at a time,
# each launch gated on 1-minute load <27 (see RULES.md / AGENTS_COMMON.md).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_lensedgal/01_build.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/02_finder.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/03_pixel.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/04_positive.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/05_inject.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/07_checks.py work/muse_lensedgal/check_positions.csv work/muse_lensedgal/checks 10
nice -n 19 ionice -c3 $PY code/muse_lensedgal/09_positive_pixel.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/10_final_decisions.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/08_finalize.py
nice -n 19 ionice -c3 $PY code/muse_lensedgal/06_make_entry.py
