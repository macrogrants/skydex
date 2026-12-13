#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_bulgecolvar/00_audit.py
$PY code/muse_bulgecolvar/01_build_screen.py
$PY code/muse_bulgecolvar/02_controls_inject.py
$PY code/muse_bulgecolvar/03_pixel.py
$PY code/muse_bulgecolvar/04_disposition.py
$PY code/muse_bulgecolvar/04b_gaia_retry.py
$PY code/muse_bulgecolvar/05_figs_entry.py
