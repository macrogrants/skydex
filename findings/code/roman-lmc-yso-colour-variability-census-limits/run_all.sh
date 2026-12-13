#!/bin/sh
# muse_lmcyso pipeline, in order. One gated worker at a time on kurn:
# check 1-minute load <27 before each launch (nothing at >=32), keep 1 core
# free, run under nice -n 19 ionice -c3 with single-threaded numeric env.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
gate() { L1=$(cut -d" " -f1 /proc/loadavg); echo "load gate: $L1"; awk -v x=$L1 "BEGIN{exit !(x<27)}"; }
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/00_stepzero.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/01_simbad.py
# RULES.md frozen 2026-12-13 after 00/01/02 calibration and before 03 counting
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/02_parent.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/03_census.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/04_pixel.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/05_disposition.py
gate; nice -n 19 ionice -c3 $PY code/skydex/match.py --csv work/muse_lmcyso/skydex_input.csv --ra-col ra --dec-col dec --id-col id --radius 10
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/06_figures.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/07_make_entry.py
gate; nice -n 19 ionice -c3 $PY code/muse_lmcyso/08_bundle.py
# staging dry run (planted-file proof recorded in HANDOFF.md):
# sh skydex/muse_lmcyso/stage_muse_lmcyso.sh <scratch-checkout>
