#!/bin/sh
# muse_lmc213excess pipeline, in order. One worker at a time on kurn:
# check 1-minute load <40 before each launch (brief gate; never launch at
# load >=48), keep 1 core free, run under nice -n 19 ionice -c3 with
# single-threaded numeric env.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
gate() { L1=$(cut -d" " -f1 /proc/loadavg); echo "load gate: $L1"; awk -v x=$L1 "BEGIN{exit !(x<40)}"; }
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/00_stepzero.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/01_simbad.py
# RULES.md frozen 2026-12-13 after 00/01/02 calibration and before 03 counting
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/02_parent.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/03_census.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/04_pixel.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/05_disposition.py
if [ $(wc -l < work/muse_lmc213excess/skydex_input.csv) -gt 1 ]; then gate; nice -n 19 ionice -c3 $PY code/skydex/match.py --csv work/muse_lmc213excess/skydex_input.csv --ra-col ra --dec-col dec --id-col id --radius 10 > work/muse_lmc213excess/skydex_matches.txt; else echo "no headline unknowns: skydex match.py not run" > work/muse_lmc213excess/skydex_matches.txt; fi
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/06_figures.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/07_make_entry.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmc213excess/08_bundle.py
# staging dry run (planted-file proof recorded in HANDOFF.md):
# sh skydex/muse_lmc213excess/stage_muse_lmc213excess.sh <scratch-checkout>
