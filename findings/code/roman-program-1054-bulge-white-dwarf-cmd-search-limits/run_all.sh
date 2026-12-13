#!/bin/sh
# muse_wdbulge pipeline, in order. Run from the project root with .venv/bin/python.
# Every step was run under: nice -n 19 ionice -c3, OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1, 1 worker, launched only while 1-min load < 27.
set -e
PY=.venv/bin/python
$PY code/muse_wdbulge/00_audit.py
$PY code/muse_wdbulge/01_theory.py
$PY code/muse_wdbulge/02_build.py
$PY code/muse_wdbulge/03_calib.py
# Amendment A2 (in RULES.md) and results/box_frozen.json are frozen HERE, after
# calibration aggregates only and before any box count:
$PY code/muse_wdbulge/04_count.py
$PY code/muse_wdbulge/05_gaia.py
$PY code/muse_wdbulge/06_pixel.py
$PY code/muse_wdbulge/07_inject.py
$PY code/muse_wdbulge/08_summary_figs.py
$PY code/muse_wdbulge/09_make_entry.py
