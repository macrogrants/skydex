#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L"
$P code/muse_bulgegaia4xp/00_sample.py
$P code/muse_bulgegaia4xp/01_canary.py
$P code/muse_bulgegaia4xp/02_gaia_union.py
$P code/muse_bulgegaia4xp/03_match.py
$P code/muse_bulgegaia4xp/04_fetch_apxp.py
$P code/muse_bulgegaia4xp/05_classify.py
$P code/muse_bulgegaia4xp/06_controls.py
$P code/muse_bulgegaia4xp/07_dedupe.py
$P code/muse_bulgegaia4xp/08_pixel.py
$P code/muse_bulgegaia4xp/09_figs_entry.py
