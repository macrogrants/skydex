#!/bin/sh
set -e
cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 01_stepzero 02_simbad 03_census 03b_diag 04_pixel 05_figs_entry 06_make_entry; do
  L=$(cut -d" " -f1 /proc/loadavg)
  if awk -v l="$L" 'BEGIN{exit !(l<27)}'; then :; else echo "load gate hold at $s load=$L" >&2; exit 1; fi
  nice -n 19 ionice -c3 .venv/bin/python code/muse_orionyso/$s.py
done
