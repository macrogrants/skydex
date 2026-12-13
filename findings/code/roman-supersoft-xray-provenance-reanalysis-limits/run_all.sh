#!/bin/sh
# muse_supersoft pipeline (1 worker; gate: launch only while 1-min load < 35)
set -e
L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L"
nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_supersoft/01_subset.py
nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_supersoft/02_fresh_simbad.py
nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python code/skydex/match.py --csv work/muse_supersoft/subset_matches.csv --ra-col ra --dec-col dec --id-col main_id --radius 10 --out work/muse_supersoft/skydex_match_S.csv
nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_supersoft/03_make_entry.py
