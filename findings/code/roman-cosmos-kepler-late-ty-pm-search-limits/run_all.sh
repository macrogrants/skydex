#!/bin/sh
# muse_ydwarfpm pipeline, run from the project root.
# Rules frozen first: work/muse_ydwarfpm/RULES.md (2026-12-13 16:00 UTC).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_ydwarfpm/01_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ydwarfpm/02_make.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_ydwarfpm/03_make_entry.py
