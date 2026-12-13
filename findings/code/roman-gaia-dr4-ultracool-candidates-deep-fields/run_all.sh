#!/bin/sh
# Gated pipeline for muse_gaiadr4ucool. Load gate: caller must check 1-min load <27 before each worker (see RULES.md).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/00_step0_aggregates.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/01_build_parent.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/02_select.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/02b_shuffle.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/03_bprp_errors.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/03b_make_finalist_input.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/04_checks.py work/muse_gaiadr4ucool/results/finalist_input.csv 10
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/04b_simbad_sep.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/05_pixel.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/06_assemble.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/07_figs.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4ucool/08_make_entry.py
