#!/bin/sh
# muse_clusteraz pipeline. Run from project root. 1 worker only; caller checks 1-min load <27 before each launch.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusteraz/00_audit.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusteraz/01_search.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusteraz/02_inject.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusteraz/03_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusteraz/04_checks.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusteraz/05_make_entry.py
