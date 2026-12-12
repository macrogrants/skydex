#!/bin/sh
# muse_ymclusters pipeline, in order. Run from project root. 1 worker, gated (see gated_chain.sh).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/00_positive_control.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/01_calibration.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/02_select_counts.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/03_inject.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/04_pixel.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/05_catalogue.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/06_limits_fig.py
