#!/bin/sh
set -e
# muse_gaiadr4exobulge pipeline. Run from project root. 1 worker, nice/ionice,
# thread vars =1 before numpy (also set inside each script). Load gate <27 checked
# by the operator before each launch (AGENTS_COMMON.md ceiling 32; nothing at >=32).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/00_tap_schema_inventory.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/01_prepare.py
# RULES.md frozen 2026-12-13 in the work folder before any bulge cone/box count (see HANDOFF.md)
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/02_controls_fetch.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/03_match.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/04_lc_dip.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/05_disposition.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/06_figs.py
nice -n 19 ionice -c3 $PY code/muse_gaiadr4exobulge/07_entry.py
echo ALLDONE
