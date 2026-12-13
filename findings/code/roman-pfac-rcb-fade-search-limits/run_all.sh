#!/bin/bash
# muse_rcb run_all: 1 worker at a time, load<35 gate before each launch.
set -e
cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate(){ L=$(cut -d' ' -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "load gate closed ($L)"; exit 1; }; }
run(){ gate; nice -n 19 ionice -c3 .venv/bin/python "code/muse_rcb/$1.py" $2; }
run 01_rcb real
run 01_rcb scramble
run 01_rcb inverted
run 01_rcb inject
run 02_vet ""
run 03_figures_summary ""
run 04_catalogues ""
nice -n 19 ionice -c3 .venv/bin/python code/muse_rcb/05_make_entry.py
