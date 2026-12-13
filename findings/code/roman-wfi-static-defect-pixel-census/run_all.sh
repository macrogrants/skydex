#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_hotpix/01_census.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hotpix/02_analyze.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hotpix/03_figs.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_hotpix/04_make_entry.py
echo "stage with: sh skydex/muse_hotpix/stage_muse_hotpix.sh <scratch-checkout>"
