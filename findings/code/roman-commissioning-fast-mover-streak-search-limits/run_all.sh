#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/01_inventory.py
# 02_slim1020.py retained for provenance; 1020 catalogues are read directly from the cached concatenated files (amendment 2026-12-12)
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/03_search.py 1020
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/04_static.py 1020
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/06_fetch1084.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/03_search.py 1084
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/04_static.py 1084
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/07_positive.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/08_pixels.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/08b_pa.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/09_inject.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/10_latent.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/11_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_streaks/12_build_entry.py
