#!/bin/bash
# muse_ringgalaxies pipeline (run from the project root). 1 worker, nice/ionice, threads=1.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_ringgalaxies/01_build.py
$PY code/muse_ringgalaxies/02_stamps.py
# blind visual classification of sheets/ -> work/muse_ringgalaxies/classifications.csv (manual, by code)
$PY code/muse_ringgalaxies/04_zoom.py <clear/probable codes>
$PY code/muse_ringgalaxies/05_measure.py <clear/probable/resonance codes>
$PY code/muse_ringgalaxies/03_checks.py work/muse_ringgalaxies/candidates.csv 10
$PY code/muse_ringgalaxies/06_summary.py
$PY code/muse_ringgalaxies/07_make_entry.py
bash skydex/muse_ringgalaxies/stage_muse_ringgalaxies.sh
