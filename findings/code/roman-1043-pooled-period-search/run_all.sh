#!/bin/bash
# muse_1043deepvar pipeline, run from the project root. 1 worker; load gate in 00_download.py.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=${PY:-.venv/bin/python}
nice -n 19 $PY code/muse_1043deepvar/00_download.py
nice -n 19 $PY code/muse_1043deepvar/01_build.py
nice -n 19 $PY code/muse_1043deepvar/02_lc_ls.py
nice -n 19 $PY code/muse_1043deepvar/03_finalists.py
nice -n 19 $PY code/muse_1043deepvar/04_injections.py
nice -n 19 $PY code/muse_1043deepvar/05_pixel.py
nice -n 19 $PY code/muse_1043deepvar/06_known.py
nice -n 19 $PY code/muse_1043deepvar/07_figs.py
