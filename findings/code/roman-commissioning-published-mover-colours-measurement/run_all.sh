#!/bin/sh
# muse_kbocolors pipeline (project root). 1 worker; agent checks load gate (<27 start, >=32 nothing) before launching.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_kbocolors/01_assemble.py
nice -n 19 ionice -c3 $PY code/muse_kbocolors/02_measure.py
nice -n 19 ionice -c3 $PY code/muse_kbocolors/03_colours.py
nice -n 19 ionice -c3 $PY code/muse_kbocolors/04_stars.py
nice -n 19 ionice -c3 $PY code/muse_kbocolors/05_pixel.py
nice -n 19 ionice -c3 $PY code/muse_kbocolors/06_summary.py
nice -n 19 ionice -c3 $PY code/muse_kbocolors/07_build_entry.py
