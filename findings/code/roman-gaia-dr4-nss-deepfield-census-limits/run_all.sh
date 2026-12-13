#!/bin/sh
set -e
# muse_gaia4nss pipeline (wave-8). Run from project root. 1 worker, nice/ionice,
# thread vars =1 before numpy (also set inside each script). Load gate <27 checked
# by the operator before launch (AGENTS_COMMON.md ceiling 32).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/00_footprint_audit.py
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/01_tap_inventory.py
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/02_controls.py
# RULES.md frozen here (2026-12-13T05:30Z) before fetch/matching in the original run
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/03_fetch.py
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/04_match.py
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/05_diagnostics.py
nice -n 19 ionice -c3 $PY code/skydex/build_index.py
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/06_skydex_cones.py
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/07_pixels.py
nice -n 19 ionice -c3 $PY code/muse_gaia4nss/08_make_entry.py
echo ALLDONE
