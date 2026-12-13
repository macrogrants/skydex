#!/bin/sh
# muse_pfacagnvar: PFAC 1084 catalogue-AGN cross-epoch variability, ensemble renormalisation.
# Step by step only; check 1-min load <27 before each numbered step (RULES.md Sec.7). 1 worker.
set -e
cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_pfacagnvar/01_build.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_pfacagnvar/02_stats.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_pfacagnvar/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_pfacagnvar/04_figures.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_pfacagnvar/05_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_pfacagnvar/06_make_entry.py
