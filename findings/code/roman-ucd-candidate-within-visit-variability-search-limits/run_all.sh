#!/bin/sh
# muse_browndwarfvar pipeline, in order. Run from project root.
# Every step: ONE worker, nice -n 19 ionice -c3, thread vars =1 (set in scripts),
# launch only while 1-minute load < 27 (check /proc/loadavg before each step).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_browndwarfvar/01_build_lc.py
.venv/bin/python code/muse_browndwarfvar/02_stats.py
.venv/bin/python code/muse_browndwarfvar/03_vet_inject.py
.venv/bin/python code/muse_browndwarfvar/04_pixel.py
.venv/bin/python code/muse_browndwarfvar/05_summary.py
.venv/bin/python code/muse_browndwarfvar/06_per_target.py
