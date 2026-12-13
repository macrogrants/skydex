#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
# Load gate (<27) is checked by the operator before each worker launch; 01_select and 02_pixel are the two workers, run sequentially.
nice -n 19 ionice -c3 .venv/bin/python code/muse_hiigal/00_theory.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hiigal/01_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hiigal/02_pixel.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hiigal/03_known.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hiigal/04_figures.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hiigal/05_make_entry.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hiigal/06_bundle.py
