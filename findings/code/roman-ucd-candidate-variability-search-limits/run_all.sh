#!/bin/sh
# muse_ucdvar pipeline, in order. Run from the project root with the project
# interpreter. Each numeric step is single-threaded (thread vars set in the
# scripts before numpy import); launch only while 1-minute load < 26, at most
# 2 computing workers, under nice -n 19 ionice -c3 in the original environment:
#   cut -d' ' -f1 /proc/loadavg
set -e
PY=.venv/bin/python
$PY code/muse_ucdvar/01_build_lc.py
$PY code/muse_ucdvar/02_stats.py
$PY code/muse_ucdvar/03_ucd_ensemble.py
$PY code/muse_ucdvar/04_vet.py
$PY code/muse_ucdvar/05_summary.py
$PY code/muse_ucdvar/06_figures.py
$PY code/muse_ucdvar/07_make_entry.py
