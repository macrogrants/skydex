#!/bin/zsh
# Full order (run under nice/ionice with thread vars=1; see run_gated.sh for the load-gated launcher).
# Run from the project root (paths below are relative to it).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_photrepeat/00_audit.py
.venv/bin/python code/muse_photrepeat/01_measure.py
.venv/bin/python code/muse_photrepeat/02_figs_summary.py
.venv/bin/python code/muse_photrepeat/03_make_entry.py
