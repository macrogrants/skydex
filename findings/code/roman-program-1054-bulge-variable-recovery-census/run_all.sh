#!/bin/sh
# muse_bulgecross chain: 1 worker, load gate below 27 before each step.
set -e
cd "$(dirname "$0")/../.."
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting"; exit 1; }; }
PY=.venv/bin/python
run() { gate; echo "== $1"; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 $PY code/muse_bulgecross/$1; }
run 01_catalogues.py
run 02_metrics.py
run 02b_diag.py
run 03_scrambled.py
run 03b_sinscr.py
run 04_pixel.py
run 05_entry.py
