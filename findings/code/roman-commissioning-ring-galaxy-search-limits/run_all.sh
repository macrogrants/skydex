#!/bin/sh
# muse_ringgal reproduce chain (run from project root, 1 worker at a time)
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_ringgal/00_counts.py
.venv/bin/python code/muse_ringgal/01_build.py
.venv/bin/python code/muse_ringgal/02_stamps.py
# visual_classes.csv is recorded by the inspecting agent from the blind sheets/zooms before this step
.venv/bin/python code/muse_ringgal/04_zoom.py RG-1049-06 RG-1049-07 RG-1049-11 RG-1049-17 RG-1049-21 RG-1049-29 RG-1062-02 RG-1062-04 RG-1062-11 RG-1062-15 RG-1062-17 RG-1062-20 RG-1062-21 RG-1062-24 RG-1062-30 RG-1084-01 RG-1084-04 RG-1084-05 RG-1084-09 RG-1084-11 RG-1084-21
.venv/bin/python code/muse_ringgal/05_summary.py
.venv/bin/python code/muse_ringgal/07_inject.py
.venv/bin/python code/muse_ringgal/08_score_inject.py
.venv/bin/python code/muse_ringgal/07_inject_v2.py
.venv/bin/python code/muse_ringgal/09_score_inject2.py
.venv/bin/python code/muse_ringgal/03_checks.py work/muse_ringgal/ringlike.csv 10
.venv/bin/python code/muse_ringgal/06_make_entry.py
