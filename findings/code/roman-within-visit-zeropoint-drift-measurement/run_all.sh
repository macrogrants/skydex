#!/bin/sh
# muse_zpdrift reproduce chain, run from project root. All steps single-threaded;
# wrap the measure step in run_gated.sh for the load gate when run on the shared host.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_zpdrift/00_audit.py
.venv/bin/python code/muse_zpdrift/01_measure.py
.venv/bin/python code/muse_zpdrift/02_figs_summary.py
.venv/bin/python code/muse_zpdrift/03_make_entry.py
