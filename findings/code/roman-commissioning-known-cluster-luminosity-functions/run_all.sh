#!/bin/sh
set -e
# Run from project root. Check 1-minute load < 27 before each python step (task gate).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(cut -d" " -f1 /proc/loadavg); echo "load $L"
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterLF/00_design_simbad.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterLF/01_setup.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterLF/02_measure.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterLF/03_secondary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterLF/04_figs.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterLF/05_make_entry.py
nice -n 19 ionice -c3 .venv/bin/python code/skydex/match.py --csv work/muse_clusterLF/results/clusters_final.csv --ra-col ra_used --dec-col dec_used --id-col cluster_id --radius 120 --out work/muse_clusterLF/results/skydex_matches.csv
