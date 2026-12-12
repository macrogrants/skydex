#!/bin/zsh
# run from the project root (relative paths below)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_ghostcensus/01_inventory_select.py
.venv/bin/python code/muse_ghostcensus/02_profiles.py
.venv/bin/python code/muse_ghostcensus/03_summary.py
.venv/bin/python code/muse_ghostcensus/04_catalogue_checks.py
.venv/bin/python code/muse_ghostcensus/05_cutouts_verify.py
.venv/bin/python code/muse_ghostcensus/06_disposition.py
.venv/bin/python code/muse_ghostcensus/07_make_entry.py
