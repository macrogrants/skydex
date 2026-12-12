#!/bin/sh
# muse_490 follow-up: [KLI2012] 490 excess assessment. Run from project root.
# Each numeric step must be launched only while 1-min load < 26 (see RULES.md);
# run_all.sh is the record of order, launchers gate externally.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_490/01_inventory.py
$PY code/muse_490/02_build.py 0
$PY code/muse_490/02_build.py 1
$PY code/muse_490/03_analyse.py
$PY code/muse_490/04_figs.py
$PY code/muse_490/05_make_entry.py
