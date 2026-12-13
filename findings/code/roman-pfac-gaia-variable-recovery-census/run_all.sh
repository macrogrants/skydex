#!/bin/sh
set -e
cd "./../.."
gate() { L=10.87; echo "load1="; awk -v l="" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting"; exit 1; }; }
PY=.venv/bin/python
run() { gate; echo "== "; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1  code/muse_gaiavars/; }
run 00_audit.py
run 01_gaia_tap.py
run 02_match.py
run 03_expanded.py
run 04_tables_figs.py
run 05_entry.py
