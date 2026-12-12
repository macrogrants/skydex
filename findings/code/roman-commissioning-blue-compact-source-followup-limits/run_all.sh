#!/bin/sh
# blueforced follow-up: commands in order (run from project root, load gate <27 per worker launch, 1 worker)
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/01_point_pixel.py 1062
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/01_point_pixel.py 1049
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/01_point_pixel.py 1084
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/02_forced.py 1062
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/02_forced.py 1084
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/02_forced.py 1049
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/01b_merge.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/02b_diag.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/03_bcd.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/03b_bcd_corrected.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/04_figures.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_blueforced/05_make_entry.py
