#!/bin/sh
# muse_starflat reproduce chain, run from project root. Single-threaded;
# on the shared host wrap 01_measure.py in run_gated.sh (load gate <27).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_starflat/00_audit.py
.venv/bin/python code/muse_starflat/00b_position_audit.py
.venv/bin/python code/muse_starflat/01_measure.py
.venv/bin/python code/muse_starflat/02_figs_summary.py
.venv/bin/python code/muse_starflat/03_make_entry.py
