#!/bin/sh
# muse_rtnkep rebuild in order (kurn only). 1 worker. Census/planted/
# inventory/pilot gate each unit on 1-min load (exit 3 at load>=40, rerun
# resumes from saved chunks/csv; never start at load>=48).
# Threads=1 in every script before numpy import.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
NICE="nice -n 19"
command -v ionice >/dev/null 2>&1 && NICE="nice -n 19 ionice -c3"
$NICE $P code/muse_rtnkep/00_inventory.py
$NICE $P code/muse_rtnkep/01_select.py
$NICE $P code/muse_rtnkep/02_pilot.py
$NICE $P code/muse_rtnkep/03_census.py
$NICE $P code/muse_rtnkep/04_planted.py
$NICE $P code/muse_rtnkep/05_analyze.py
$NICE $P code/muse_rtnkep/06_figs.py
$NICE $P code/muse_rtnkep/07_make_entry.py
