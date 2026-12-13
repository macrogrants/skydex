#!/bin/sh
# muse_metalpoorstars pipeline, in order. Run from the project root.
# Every numeric step: check 1-min load <35 first, 1 worker max,
# nice -n 19 ionice -c3, thread vars =1 (also set at script tops).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/01_locus.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/02_select.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/03_gaia.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/04_prep_pixel.py
$PY code/skydex/match.py --csv work/muse_metalpoorstars/pixel_set.csv ra dec 10
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/05_pixel.py
# Amendment A3 rerun (1062 orientation fix) if the first-run 1062 stamps fail visual inspection:
# nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/05_pixel.py 1062
$PY code/skydex/match.py --csv work/muse_metalpoorstars/pixel_set_unique.csv ra dec 10
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/06_adjudicate.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/07_sheets.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/07b_sheets_supported.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/08_visual.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/09_figures.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/10_tables.py
nice -n 19 ionice -c3 $PY code/muse_metalpoorstars/11_make_entry.py
