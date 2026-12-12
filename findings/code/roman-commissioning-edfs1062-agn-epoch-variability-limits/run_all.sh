#!/bin/sh
# muse_agnexpoch: EDFS 1062 catalogue-AGN cross-epoch variability, ensemble renormalisation.
# Step by step only; check 1-min load <27 before each numbered step (RULES.md Sec.7). 1 worker.
set -e
cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_agnexpoch/01_build.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_agnexpoch/01b_rematch.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_agnexpoch/02_stats.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_agnexpoch/03b_pixel2.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_agnexpoch/04_figures.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_agnexpoch/05_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_agnexpoch/06_make_entry.py
