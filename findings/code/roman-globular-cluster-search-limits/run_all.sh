#!/bin/sh
# muse_gc pipeline, in order. Run from the project root.
# The sample builder reads the cached L3 sky-cell L4 catalogues in
# work/highz/cat/<prog>/ (built by code/highz/01_fetch_l3cat.py from the
# public bucket); if that cache is absent, run that script first.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_gc/00_simbad_targets.py
nice -n 19 ionice -c3 $PY code/muse_gc/01_build_sample.py
nice -n 19 ionice -c3 $PY code/muse_gc/02_analyse.py
nice -n 19 ionice -c3 $PY code/muse_gc/03_simbad_gcl.py
nice -n 19 ionice -c3 $PY code/muse_gc/04_diagnostic.py
nice -n 19 ionice -c3 $PY code/muse_gc/05_inject.py
nice -n 19 ionice -c3 $PY code/muse_gc/06_pixel.py
nice -n 19 ionice -c3 $PY code/muse_gc/07_limits_fig.py
