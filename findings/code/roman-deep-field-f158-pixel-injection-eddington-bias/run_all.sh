#!/bin/sh
# muse_eddington rebuild, in order. Run from the project root on kurn.
# RULES.md (work/muse_eddington/RULES.md) was frozen 2026-12-12 before any injection.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for TIER in L2 L3; do
  for P in 1049 1062 1084; do
    nice -n 19 ionice -c3 .venv/bin/python code/muse_eddington/01_inject.py $TIER $P
  done
done
nice -n 19 ionice -c3 .venv/bin/python code/muse_eddington/02_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_eddington/03_make_entry.py
