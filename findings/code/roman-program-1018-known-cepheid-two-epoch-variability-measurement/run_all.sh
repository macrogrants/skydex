#!/bin/bash
# muse_cephvar18 chain, in order. Rules were frozen (work RULES.md, 2026-12-13)
# before 01_measure.py was run; see Amendment A1 in RULES.md for a loader fix.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python -u -W ignore code/muse_cephvar18/00_stepzero.py
nice -n 19 ionice -c3 .venv/bin/python -u -W ignore code/muse_cephvar18/01_measure.py
nice -n 19 ionice -c3 .venv/bin/python -u -W ignore code/muse_cephvar18/02_fig.py
nice -n 19 ionice -c3 .venv/bin/python -u -W ignore code/muse_cephvar18/03_entry.py
