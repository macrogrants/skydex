#!/bin/sh
# muse_bulgesn chain (run from project root): 1 worker, load gate <27
# checked before the search queue and before each later step.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting"; exit 75; }; }
gate; nice -n 19 ionice -c3 $PY code/muse_bulgesn/run_queue.py
gate; nice -n 19 ionice -c3 $PY code/muse_bulgesn/02_collect.py
gate; nice -n 19 ionice -c3 $PY code/muse_bulgesn/03_inject.py
gate; nice -n 19 ionice -c3 $PY code/muse_bulgesn/04_pixelvet.py --cap 20
gate; nice -n 19 ionice -c3 $PY code/muse_bulgesn/05_catalogue.py
gate; nice -n 19 ionice -c3 $PY code/muse_bulgesn/06_figures.py
gate; nice -n 19 ionice -c3 $PY code/muse_bulgesn/07_entry.py
