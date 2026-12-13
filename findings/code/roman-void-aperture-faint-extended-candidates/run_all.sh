#!/bin/bash
# muse_voiddwarfs pipeline. RULES frozen 2026-12-13 before any counts.
# 1 worker max, load<35 gate per worker launch (see run_gated.sh for the
# pixel stage), nice -n 19 ionice -c3, single-threaded env vars before numpy.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_voiddwarfs/01_catalogue.py
$PY code/muse_voiddwarfs/02_pixel.py
$PY code/muse_voiddwarfs/04_classify.py
$PY code/muse_voiddwarfs/03_checks.py
$PY code/muse_voiddwarfs/04_summary.py
$PY code/muse_voiddwarfs/05_draft.py
