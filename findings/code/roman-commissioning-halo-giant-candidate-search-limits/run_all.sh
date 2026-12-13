#!/bin/sh
# muse_halogiants pipeline, in order. Run from the project root.
# Every numeric step: check 1-min load <35 first, 1 worker max,
# nice -n 19 ionice -c3, thread vars =1 (also set at script tops).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3 $PY code/muse_halogiants/01_locus.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/01b_gaia_locus.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/02_select.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/03_gaia.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/04_prep_pixel.py
$PY code/skydex/match.py --csv work/muse_halogiants/pixel_set.csv ra dec 10
nice -n 19 ionice -c3 $PY code/muse_halogiants/05_pixel.py
$PY code/skydex/match.py --csv work/muse_halogiants/pixel_set_unique.csv ra dec 10
nice -n 19 ionice -c3 $PY code/muse_halogiants/06_adjudicate.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/07_sheets.py
# 08_visual.py encodes the visual verdicts recorded after viewing 07_sheets output
nice -n 19 ionice -c3 $PY code/muse_halogiants/08_visual.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/09_figures.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/10_tables.py
nice -n 19 ionice -c3 $PY code/muse_halogiants/11_make_entry.py
