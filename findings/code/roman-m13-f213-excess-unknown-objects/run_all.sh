#!/bin/sh
# muse_m13213excess pipeline, in order. One worker at a time on kurn:
# check 1-minute load <40 before each launch (brief gate; never launch at
# load >=48), keep 1 core free, run under nice -n 19 ionice -c3 with
# single-threaded numeric env.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
gate() { L1=$(cut -d" " -f1 /proc/loadavg); echo "load gate: $L1"; awk -v x=$L1 "BEGIN{exit !(x<40)}"; }
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/00_stepzero.py
# RULES.md frozen 2026-12-13 after 00 calibration and before 01 counting
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/01_census.py
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/02_pixel.py
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/02b_pixel_v2.py
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/03_disposition.py
gate; nice -n 19 ionice -c3 $PY code/skydex/match.py --csv work/muse_m13213excess/skydex_input.csv --ra-col ra --dec-col dec --id-col id --radius 10 > work/muse_m13213excess/skydex_matches.txt
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/04_figures.py
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/04b_montage.py
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/05_finalize.py
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/06_make_entry.py
gate; nice -n 19 ionice -c3 $PY code/muse_m13213excess/07_bundle.py
# staging dry run (planted-file proof recorded in HANDOFF.md):
# sh skydex/muse_m13213excess/stage_muse_m13213excess.sh <scratch-checkout>
