#!/bin/sh
# muse_gaia4spec pipeline in order (1 worker, load<35 gate per launch, threads=1, nice/ionice in caller env)
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_gaia4spec/01_inventory.py
.venv/bin/python code/muse_gaia4spec/02_footprint.py
.venv/bin/python code/muse_gaia4spec/02b_cones.py
.venv/bin/python code/muse_gaia4spec/03_match.py
.venv/bin/python code/muse_gaia4spec/04_listC.py
.venv/bin/python code/muse_gaia4spec/05_pixel.py
.venv/bin/python code/muse_gaia4spec/06_make_draft.py
