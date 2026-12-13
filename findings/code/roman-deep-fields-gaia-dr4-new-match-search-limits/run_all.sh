#!/bin/sh
# muse_gaia4new pipeline. Rules frozen 2026-12-13 BEFORE matching (work/muse_gaia4new/RULES.md).
# 1 computing worker; check 1-min load <35 (cut -d' ' -f1 /proc/loadavg) before each launch.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
echo "load: $(cut -d' ' -f1 /proc/loadavg)"
nice -n 19 ionice -c3 $PY code/muse_gaia4new/01_dr4_inventory.py
echo "load: $(cut -d' ' -f1 /proc/loadavg)"
# only if inventory found gaiadr4.gaia_source and control passed (see tap_inventory_log.txt DR4_STATUS)
# NOTE: 02_dr4_query.py (0.5-deg BETWEEN strips) and 02b/02c tests documented HTTP 408 / 60 s
# server cap in dr4_query_log.txt; the successful query path is the cone script (RULES A2).
nice -n 19 ionice -c3 $PY code/muse_gaia4new/02e_dr4_cones.py
echo "load: $(cut -d' ' -f1 /proc/loadavg)"
nice -n 19 ionice -c3 $PY code/muse_gaia4new/03_match.py
nice -n 19 ionice -c3 $PY code/muse_gaia4new/04_candidates.py
# skydex cones for new candidates (match.py only), e.g.:
# $PY code/skydex/match.py --csv work/muse_gaia4new/new_candidates.csv --id-col rid --radius 10
nice -n 19 ionice -c3 $PY code/muse_gaia4new/05_pixels.py   # only if new_candidates.csv non-empty
nice -n 19 ionice -c3 $PY code/muse_gaia4new/06_summary.py
