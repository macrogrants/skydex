#!/bin/sh
# muse_satellitehosts: run from project root. Each step single-threaded; check load below 27 before each launch.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
nice -n 19 ionice -c3 $P code/muse_satellitehosts/01_calibration.py
nice -n 19 ionice -c3 $P code/muse_satellitehosts/02_select_counts.py
nice -n 19 ionice -c3 $P code/muse_satellitehosts/02b_fallback_offsets.py
nice -n 19 ionice -c3 $P code/muse_satellitehosts/03_inject.py
nice -n 19 ionice -c3 $P code/muse_satellitehosts/04_pixel.py
nice -n 19 ionice -c3 $P code/muse_satellitehosts/05_catalogue.py
nice -n 19 ionice -c3 $P code/muse_satellitehosts/06_limits_fig.py
nice -n 19 ionice -c3 $P code/muse_satellitehosts/07_make_draft.py
