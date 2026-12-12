#!/bin/sh
# muse_streams pipeline. Run from project root. Rules were frozen in
# work/muse_streams/RULES.md (2026-12-12) before any line maxima were computed.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
for p in 1049 1062 1084; do nice -n 19 ionice -c3 $PY code/muse_streams/01_build.py $p; done
for p in 1049 1062 1084; do nice -n 19 ionice -c3 $PY code/muse_streams/02_samples.py $p; done
for p in 1049 1062 1084; do for s in all colour; do nice -n 19 ionice -c3 $PY code/muse_streams/03_search.py $p $s; done; done
nice -n 19 ionice -c3 $PY code/muse_streams/04_inject.py 1062 12
nice -n 19 ionice -c3 $PY code/muse_streams/04_inject.py 1049 24
for p in 1049 1062 1084; do for s in all colour; do nice -n 19 ionice -c3 $PY code/muse_streams/05_pixel.py $p $s; done; done
for p in 1049 1062 1084; do for s in all colour; do nice -n 19 ionice -c3 $PY code/muse_streams/06_checks.py $p $s; done; done
nice -n 19 ionice -c3 $PY code/muse_streams/07_tables.py
