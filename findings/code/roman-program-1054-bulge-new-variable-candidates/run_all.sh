#!/bin/sh
# muse_bulgevarnew chain: 1 worker, load gate below 27 before each step.
set -e
cd "$(dirname "$0")/../.."
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting"; exit 1; }; }
PY=.venv/bin/python
run() { gate; echo "== $1"; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 $PY code/muse_bulgevarnew/$1; }
run 01_screen.py
run 02_refit.py
run 03_exclude.py
run 02b_n1.py
run 04_pixel.py
run 05_cones.py
run 06_figs.py
run 07_entry.py
