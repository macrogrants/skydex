#!/bin/bash
# muse_deltasct run_all: max 1 computing worker, load<35 gate re-checked before
# every launch (exits rather than launching if the gate fails).
set -e
cd .
gate() { L=$(cut -d' ' -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "load gate: not launching ($L)"; exit 1; }; }
PY() { gate; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$@"; }
PY code/muse_deltasct/01_inventory.py
PY code/muse_deltasct/02_search.py 0 1
PY code/muse_deltasct/03_controls.py scramble
PY code/muse_deltasct/03_controls.py inject
PY code/muse_deltasct/04_vet.py
PY code/muse_deltasct/05_catalogues.py
PY code/muse_deltasct/06_figures_summary.py
PY code/muse_deltasct/06_dedupe.py
PY code/muse_deltasct/07_make_entry.py
