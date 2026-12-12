#!/bin/sh
# muse_filaments pipeline. Run from project root. 1 worker only; check 1-min load <27 before each launch.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
nice -n 19 ionice -c3  code/muse_filaments/00_audit.py
nice -n 19 ionice -c3  code/muse_filaments/01_search.py
nice -n 19 ionice -c3  code/muse_filaments/02_inject.py
nice -n 19 ionice -c3  code/muse_filaments/03_summary.py
nice -n 19 ionice -c3  code/muse_filaments/04_make_entry.py
