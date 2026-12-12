#!/bin/sh
# muse_activeast pipeline (project root). 1 worker, gated: start only while 1-min load <27.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_activeast/01_assemble.py
$PY code/muse_activeast/02_measure_cat.py
$PY code/muse_activeast/02b_r4.py
$PY code/muse_activeast/03_aggregate.py
$PY code/muse_activeast/04_pixel.py top1
$PY code/muse_activeast/05_inject.py
$PY code/muse_activeast/06_latent.py
$PY code/muse_activeast/07_summary.py
$PY code/muse_activeast/08_build_entry.py
