#!/bin/sh
# muse_wdforced pipeline, in order. Run from project root.
# Each step is a single worker; check 1-min load <27 before launching (RULES).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3  code/muse_wdforced/01_build_sample.py
nice -n 19 ionice -c3  code/muse_wdforced/02_forced.py
nice -n 19 ionice -c3  code/muse_wdforced/03_groups.py
nice -n 19 ionice -c3  code/muse_wdforced/04_latent.py
nice -n 19 ionice -c3  code/muse_wdforced/05_summary.py
