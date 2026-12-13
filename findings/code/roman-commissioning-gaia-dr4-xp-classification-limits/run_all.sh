#!/bin/sh
# muse_gaia4xp pipeline in order. Run from project root. Sequential TAP only (UA sky-gaia4xp/1.0).
set -e
PY=.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/01_tap_inventory.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/01b_tap_dr4cols.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/02_roman_sample.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/04_gaia_boxes.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/04b_retry_boxes.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/04c_probe.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/04d_cone_tiles.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/05_match.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/06_apxp_fetch.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/07_classify.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/08_controls_classify.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/09_dedupe.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/09b_pm_dedupe.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/09c_pm_candidates.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/09d_pixel_prep.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/10_pixel.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/11_figures_tables.py
nice -n 19 ionice -c3 $PY code/muse_gaia4xp/12_make_entry.py
